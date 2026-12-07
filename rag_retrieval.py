from sentence_transformers import CrossEncoder

from rag_config import EMBED_MODEL, RERANK_MODEL, TOP_K_RETRIEVE
from rag_embeddings import embed_query
from rag_indexing import get_collection


_reranker: CrossEncoder | None = None


def retrieve(
    query: str,
    top_k: int = 5,
    retrieve_k: int = TOP_K_RETRIEVE,
    embedding_model: str = EMBED_MODEL,
    use_reranker: bool = True,
) -> list[dict]:
    global _reranker
    collection = get_collection(embedding_model=embedding_model)
    collection_size = collection.count()
    if not collection_size:
        return []
    result = collection.query(
        query_embeddings=[embed_query(query, model_name=embedding_model)],
        n_results=min(retrieve_k, collection_size),
        include=["documents", "metadatas", "distances"],
    )
    hits = [
        {"text": document, "meta": metadata, "score": 1 - distance}
        for document, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]

    if use_reranker and RERANK_MODEL and hits:
        if _reranker is None:
            _reranker = CrossEncoder(RERANK_MODEL)
        scores = _reranker.predict([(query, hit["text"]) for hit in hits])
        for hit, score in zip(hits, scores):
            hit["score"] = float(score)
        hits.sort(key=lambda hit: hit["score"], reverse=True)

    return hits[:top_k]
