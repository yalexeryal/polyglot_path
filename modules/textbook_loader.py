"""
Загрузчик учебников из JSON-файлов.
"""

import json
from pathlib import Path


def list_available_topics() -> list[dict]:
    """
    Возвращает список всех доступных тем из папки data/textbooks/classic/ (рекурсивно).
    """
    topics_dir = Path("data/textbooks/classic")
    if not topics_dir.exists():
        return []

    topics = []
    # Рекурсивный поиск всех JSON файлов во всех подпапках
    for file_path in topics_dir.rglob("*.json"):
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            topics.append(
                {
                    "file": str(file_path.relative_to(topics_dir)),  # Относительный путь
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
    Загружает конкретную тему из JSON (рекурсивный поиск).
    """
    topics_dir = Path("data/textbooks/classic")

    # Рекурсивный поиск во всех подпапках
    for file_path in topics_dir.rglob("*.json"):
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
