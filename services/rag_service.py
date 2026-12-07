import json
from urllib.error import URLError
from urllib.request import urlopen

from rag_config import OLLAMA_HOST
from rag_generation import generate_answer
from rag_retrieval import retrieve


def check_ollama() -> bool:
    try:
        with urlopen(f"{OLLAMA_HOST.rstrip('/')}/api/tags", timeout=1):
            return True
    except (OSError, URLError):
        return False


def available_ollama_models() -> list[str]:
    try:
        with urlopen(f"{OLLAMA_HOST.rstrip('/')}/api/tags", timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError):
        return []
    return [model["name"] for model in payload.get("models", []) if "name" in model]


def answer_question(
    question: str,
    *,
    top_k: int,
    retrieval_k: int,
    embedding_model: str,
    llm_model: str,
    temperature: float,
    use_reranker: bool,
) -> tuple[str, list[dict]]:
    hits = retrieve(
        question,
        top_k=top_k,
        retrieve_k=retrieval_k,
        embedding_model=embedding_model,
        use_reranker=use_reranker,
    )
    if not hits:
        return "Je n'ai trouvé aucun passage pertinent dans les documents indexés.", []
    return generate_answer(
        question,
        hits,
        model=llm_model,
        temperature=temperature,
    ), hits
