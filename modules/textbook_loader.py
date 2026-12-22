"""
Загрузчик учебников из JSON-файлов.
"""

import json
from pathlib import Path


def list_available_topics() -> list[dict]:
    """
    Возвращает список всех доступных тем из папки data/textbooks/classic/.
    """
    topics_dir = Path("data/textbooks/classic")
    if not topics_dir.exists():
        return []

    topics = []
    for file_path in topics_dir.glob("*.json"):
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            topics.append(
                {
                    "file": file_path.name,
                    "textbook_id": data["metadata"]["textbook_id"],
                    "topic_id": data["metadata"]["topic_id"],
                    "title": data["metadata"]["title"],
                    "level": data["metadata"]["level"],
                    "exercises_count": len(data.get("exercises", [])),
                }
            )
        except (json.JSONDecodeError, KeyError) as e:
            print(f"⚠️ Ошибка загрузки {file_path}: {e}")

    return topics


def load_topic(textbook_id: str, topic_id: str) -> dict | None:
    """
    Загружает конкретную тему из JSON.
    """
    topics_dir = Path("data/textbooks/classic")
    for file_path in topics_dir.glob("*.json"):
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            if (
                data["metadata"]["textbook_id"] == textbook_id
                and data["metadata"]["topic_id"] == topic_id
            ):
                return data
        except (json.JSONDecodeError, KeyError):
            continue

    return None
