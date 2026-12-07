import hashlib
from pathlib import Path
from threading import Lock

import chromadb

from rag_chunking import chunk_document
from rag_config import CHROMA_DIR, COLLECTION, EMBED_MODEL
from rag_embeddings import embed_passages
from rag_loader import load_pdf


_client_lock = Lock()
_client: chromadb.ClientAPI | None = None


def _get_client() -> chromadb.ClientAPI:
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                _client = chromadb.PersistentClient(path=CHROMA_DIR)
    return _client


def _collection_name(embedding_model: str) -> str:
    if embedding_model == EMBED_MODEL:
        return COLLECTION
    suffix = hashlib.sha256(embedding_model.encode("utf-8")).hexdigest()[:10]
    return f"{COLLECTION}_{suffix}"


def get_collection(embedding_model: str = EMBED_MODEL):
    client = _get_client()
    return client.get_or_create_collection(
        name=_collection_name(embedding_model), metadata={"hnsw:space": "cosine"}
    )


def index_pdf(pdf_path: Path, embedding_model: str = EMBED_MODEL) -> int:
    chunks = chunk_document(load_pdf(pdf_path), source=pdf_path.name)
    if not chunks:
        return 0
    collection = get_collection(embedding_model=embedding_model)
    collection.upsert(
        ids=[chunk.id for chunk in chunks],
        documents=[chunk.text for chunk in chunks],
        embeddings=embed_passages(
            [chunk.text for chunk in chunks], model_name=embedding_model
        ),
        metadatas=[chunk.metadata for chunk in chunks],
    )
    return len(chunks)


def delete_document_chunks(source: str, embedding_model: str = EMBED_MODEL) -> None:
    collection = get_collection(embedding_model=embedding_model)
    result = collection.get(where={"source": source}, include=["metadatas"])
    ids = result.get("ids", [])
    if ids:
        collection.delete(ids=ids)


def index_folder(folder: str, embedding_model: str = EMBED_MODEL) -> None:
    collection = get_collection(embedding_model=embedding_model)
    pdfs = sorted(Path(folder).glob("*.pdf"))
    if not pdfs:
        print(f"Aucun PDF trouvé dans {folder}")
        return

    for pdf in pdfs:
        print(f"→ {pdf.name}")
        count = index_pdf(pdf, embedding_model=embedding_model)
        if not count:
            print("   (aucun chunk — PDF scanné ? voir note OCR)")
            continue
        print(f"   {count} chunks indexés")
    print(f"Total dans l'index : {collection.count()}")
