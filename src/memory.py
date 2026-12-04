import json
from pathlib import Path


MEMORY_PATH = (
    Path(__file__).resolve().parent.parent / "conversation.json"
)

def save_messages(messages):
    history = [m for m in messages if m["role"] != "system"]
    MEMORY_PATH.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_messages():
    if not MEMORY_PATH.exists():
        return []

    return json.loads(MEMORY_PATH.read_text(encoding="utf-8"))