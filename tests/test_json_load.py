"""Проверка загрузки JSON-файла учебника."""

import json
from pathlib import Path

json_path = Path("data/textbooks/classic/golitsynsky_present_simple.json")

if not json_path.exists():
    print(f"❌ Файл не найден: {json_path}")
else:
    try:
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)

        print("✅ JSON успешно загружен и валиден!")
        print(f"📚 Тема: {data['metadata']['title']}")
        print(f"📝 Правил: {len(data['grammar_rules'])}")
        print(f"🔤 Слов: {len(data['vocabulary'])}")
        print(f"🏋️ Упражнений: {len(data['exercises'])}")

    except json.JSONDecodeError as e:
        print(f"❌ Ошибка в формате JSON: {e}")
