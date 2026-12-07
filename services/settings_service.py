import json
from copy import deepcopy

from config import DATA_DIR, DEFAULT_SETTINGS, SETTINGS_FILE


def load_settings() -> dict:
    if not SETTINGS_FILE.exists():
        return deepcopy(DEFAULT_SETTINGS)

    with SETTINGS_FILE.open("r", encoding="utf-8") as settings_file:
        saved = json.load(settings_file)
    if not isinstance(saved, dict):
        raise ValueError("Le fichier de paramètres doit contenir un objet JSON.")
    return {**DEFAULT_SETTINGS, **saved}


def save_settings(settings: dict) -> None:
    merged = {**DEFAULT_SETTINGS, **settings}
    if not isinstance(merged["llm_model"], str) or not merged["llm_model"].strip():
        raise ValueError("Le nom du modèle Ollama ne peut pas être vide.")
    if not isinstance(merged["embedding_model"], str) or not merged["embedding_model"].strip():
        raise ValueError("Le nom du modèle d'embedding ne peut pas être vide.")
    if not 1 <= int(merged["top_k"]) <= 20:
        raise ValueError("Top-K doit être compris entre 1 et 20.")
    if not int(merged["top_k"]) <= int(merged["retrieval_k"]) <= 100:
        raise ValueError("Le Top-K de recherche doit être supérieur ou égal au Top-K final.")
    if not 0 <= float(merged["temperature"]) <= 2:
        raise ValueError("La température doit être comprise entre 0 et 2.")
    if merged["theme"] not in {"Clair", "Sombre"}:
        raise ValueError("Le thème doit être Clair ou Sombre.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with SETTINGS_FILE.open("w", encoding="utf-8") as settings_file:
        json.dump(merged, settings_file, ensure_ascii=False, indent=2)
