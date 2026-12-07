import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from config import DATA_DIR, DOCUMENTS_DIR, DOCUMENTS_MANIFEST
from rag_indexing import delete_document_chunks, get_collection, index_pdf


def _read_manifest() -> list[dict]:
    if not DOCUMENTS_MANIFEST.exists():
        return []
    with DOCUMENTS_MANIFEST.open("r", encoding="utf-8") as manifest_file:
        manifest = json.load(manifest_file)
    if not isinstance(manifest, list):
        raise ValueError("Le manifeste documentaire doit contenir une liste JSON.")
    return manifest


def _write_manifest(documents: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DOCUMENTS_MANIFEST.open("w", encoding="utf-8") as manifest_file:
        json.dump(documents, manifest_file, ensure_ascii=False, indent=2)


def list_documents(embedding_model: str) -> list[dict]:
    documents = _read_manifest()
    for document in documents:
        indexed_models = document.get("indexed_models") or [
            document.get("indexed_model")
        ]
        if embedding_model not in indexed_models:
            document["status"] = "Uploaded"
            document["chunks"] = 0
    return sorted(documents, key=lambda item: item["added_at"], reverse=True)


def save_upload(filename: str, content: bytes) -> dict:
    if Path(filename).suffix.lower() != ".pdf":
        raise ValueError("Seuls les fichiers PDF sont acceptés.")
    if not content:
        raise ValueError(f"Le fichier {filename} est vide.")

    digest = hashlib.sha256(content).hexdigest()
    safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(filename).stem).strip("._")
    safe_stem = safe_stem or "document"
    stored_name = f"{safe_stem[:80]}_{digest[:10]}.pdf"
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
    destination = DOCUMENTS_DIR / stored_name
    destination.write_bytes(content)

    documents = _read_manifest()
    existing = next((doc for doc in documents if doc["file_name"] == stored_name), None)
    if existing:
        return existing

    document = {
        "file_name": stored_name,
        "display_name": Path(filename).name,
        "size": len(content),
        "added_at": datetime.now(timezone.utc).isoformat(),
        "status": "Uploaded",
        "chunks": 0,
        "indexed_model": None,
        "error": "",
    }
    documents.append(document)
    _write_manifest(documents)
    return document


def index_document(file_name: str, embedding_model: str) -> int:
    documents = _read_manifest()
    document = next((item for item in documents if item["file_name"] == file_name), None)
    if document is None:
        raise FileNotFoundError(f"Document introuvable dans le manifeste : {file_name}")

    document["status"] = "Processing"
    document["error"] = ""
    _write_manifest(documents)

    try:
        count = index_pdf(DOCUMENTS_DIR / file_name, embedding_model=embedding_model)
    except (OSError, ValueError, RuntimeError):
        document["status"] = "Error"
        document["error"] = "Échec de l'extraction ou de l'indexation."
        _write_manifest(documents)
        raise

    document["chunks"] = count
    document["indexed_model"] = embedding_model if count else None
    if count:
        indexed_models = set(document.get("indexed_models", []))
        indexed_models.add(embedding_model)
        document["indexed_models"] = sorted(indexed_models)
    document["status"] = "Indexed" if count else "Error"
    document["error"] = "" if count else "Aucun chunk généré; le PDF a été conservé."
    _write_manifest(documents)
    return count


def delete_document(file_name: str) -> None:
    documents = _read_manifest()
    document = next((item for item in documents if item["file_name"] == file_name), None)
    if document is None:
        raise FileNotFoundError(f"Document introuvable dans le manifeste : {file_name}")

    indexed_models = document.get("indexed_models") or [
        document.get("indexed_model")
    ]
    for model in filter(None, indexed_models):
        delete_document_chunks(file_name, embedding_model=model)

    file_path = DOCUMENTS_DIR / file_name
    if file_path.exists():
        file_path.unlink()
    _write_manifest([item for item in documents if item["file_name"] != file_name])


def get_index_stats(embedding_model: str) -> dict:
    collection = get_collection(embedding_model=embedding_model)
    records = collection.get(include=["metadatas"])
    metadatas = records.get("metadatas") or []
    sources = {metadata.get("source") for metadata in metadatas if metadata}
    return {
        "documents": len(sources),
        "chunks": collection.count(),
        "status": "Connectée",
    }
