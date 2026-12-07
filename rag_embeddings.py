from sentence_transformers import SentenceTransformer

from rag_config import EMBED_MODEL


_embedders: dict[str, SentenceTransformer] = {}


def get_embedder(model_name: str = EMBED_MODEL) -> SentenceTransformer:
    if model_name not in _embedders:
        _embedders[model_name] = SentenceTransformer(model_name)
    return _embedders[model_name]


def embed_passages(
    texts: list[str], model_name: str = EMBED_MODEL
) -> list[list[float]]:
    vectors = get_embedder(model_name).encode(
        [f"passage: {text}" for text in texts],
        normalize_embeddings=True,
        batch_size=32,
        show_progress_bar=True,
    )
    return vectors.tolist()


def embed_query(query: str, model_name: str = EMBED_MODEL) -> list[float]:
    return get_embedder(model_name).encode(
        f"query: {query}", normalize_embeddings=True
    ).tolist()
