"""Тест генерации урока через YandexGPT."""

import json

import requests

from config.settings import settings

print("=" * 60)
print("🎓 Тест генерации урока")
print("=" * 60)

# Используем user_id=0 для теста (ключ из .env)
# В реальном приложении это будет ID залогиненного пользователя
# Для теста модифицируем функцию, чтобы она брала ключ напрямую

url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
headers = {
    "Authorization": f"Api-Key {settings.YANDEX_API_KEY}",
    "x-folder-id": settings.YANDEX_FOLDER_ID,
    "Content-Type": "application/json",
}

prompt = """Ты методист, создающий микро-уроки на 30 минут.

Тема урока: Present Simple (утвердительные предложения)
Слабые места ученика: путает формы глаголов в 3-м лице

Создай урок СТРОГО в формате JSON со следующими полями:
{
  "title": "название урока",
  "grammar": {"rule": "правило на русском", "sentences": ["предложение с ___", ...]},
  "vocabulary": {"words": [{"en": "word", "ru": "слово"}, ...]},
  "writing": {"task": "задание на письмо"}
}

ВАЖНО: Отвечай ТОЛЬКО валидным JSON, без пояснений."""

data = {
    "modelUri": f"gpt://{settings.YANDEX_FOLDER_ID}/{settings.YANDEX_MODEL}",
    "completionOptions": {"stream": False, "temperature": 0.5, "maxTokens": "1500"},
    "messages": [
        {"role": "system", "text": "Ты методист. Отвечай ТОЛЬКО валидным JSON, без пояснений."},
        {"role": "user", "text": prompt},
    ],
}

print("\n📡 Генерация урока...")
response = requests.post(url, headers=headers, json=data, timeout=60)

if response.status_code == 200:
    content = response.json()["result"]["alternatives"][0]["message"]["text"]
    print("\n✅ Урок успешно сгенерирован!")
    print("\n📄 Сырой ответ ИИ:")
    print(content[:500] + "..." if len(content) > 500 else content)

    # Пробуем распарсить JSON
    content = content.strip()
    if content.startswith("```"):
        parts = content.split("```")
        content = parts[1] if len(parts) > 1 else parts[0]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        lesson = json.loads(content)
        print("\n✅ JSON успешно распарсен!")
        print(f"\n📚 Название урока: {lesson.get('title')}")
        print(f"📝 Правило: {lesson.get('grammar', {}).get('rule', 'N/A')[:100]}...")
        print(f"🔤 Слов для изучения: {len(lesson.get('vocabulary', {}).get('words', []))}")
        print(f"✍️ Задание на письмо: {lesson.get('writing', {}).get('task', 'N/A')[:100]}...")
    except json.JSONDecodeError as e:
        print(f"\n⚠️ JSON не удалось распарсить: {e}")
        print("Это нормально для первого теста — в ai_service.py есть обработка таких случаев.")
else:
    print(f"\n❌ Ошибка {response.status_code}: {response.text}")
