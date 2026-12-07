from pathlib import Path

from rag_config import EMBED_MODEL, OLLAMA_MODEL, TOP_K_FINAL, TOP_K_RETRIEVE


ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
DOCUMENTS_MANIFEST = DATA_DIR / "documents.json"
CONVERSATIONS_FILE = DATA_DIR / "conversations.json"
SETTINGS_FILE = DATA_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "llm_model": OLLAMA_MODEL,
    "embedding_model": EMBED_MODEL,
    "top_k": TOP_K_FINAL,
    "retrieval_k": TOP_K_RETRIEVE,
    "temperature": 0.2,
    "theme": "Clair",
    "use_reranker": False,
}
