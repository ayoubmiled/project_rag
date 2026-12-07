import json
from datetime import datetime, timezone
from uuid import uuid4

from config import CONVERSATIONS_FILE, DATA_DIR


def load_conversations() -> list[dict]:
    if not CONVERSATIONS_FILE.exists():
        return []
    with CONVERSATIONS_FILE.open("r", encoding="utf-8") as history_file:
        conversations = json.load(history_file)
    if not isinstance(conversations, list):
        raise ValueError("L'historique doit contenir une liste JSON.")
    return conversations


def save_conversations(conversations: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with CONVERSATIONS_FILE.open("w", encoding="utf-8") as history_file:
        json.dump(conversations, history_file, ensure_ascii=False, indent=2)


def new_conversation() -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "id": uuid4().hex,
        "title": "Nouvelle conversation",
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }
