"""Финальный прямой тест подключения к YandexGPT."""

import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("YANDEX_API_KEY")
FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")

print("=" * 60)
print("🧪 Финальный тест YandexGPT (Нативный API)")
print("=" * 60)

if not API_KEY or not FOLDER_ID:
    print("❌ Ошибка: ключи не найдены в .env")
    exit(1)

print(f"✅ Ключи найдены. Folder: {FOLDER_ID}")

# Официальный эндпоинт Yandex Foundation Models
url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

headers = {
    "Authorization": f"Api-Key {API_KEY}",
    "x-folder-id": FOLDER_ID,
    "Content-Type": "application/json",
}

# ВАЖНО: Правильный формат URI для yandexgpt-lite
data = {
    "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite",
    "completionOptions": {"stream": False, "temperature": 0.6, "maxTokens": "100"},
    "messages": [{"role": "user", "text": "Скажи 'Работает!' одним словом."}],
}

print("\n📡 Отправка запроса...")
response = requests.post(url, headers=headers, json=data)

if response.status_code == 200:
    result = response.json()
    text = result["result"]["alternatives"][0]["message"]["text"]
    print("\n✅ ПОДКЛЮЧЕНИЕ УСПЕШНО!")
    print(f"   Ответ ИИ: {text}")
    print("\n🎉 Поздравляю! Мы победили. Ваши ключи работают идеально.")
else:
    print(f"\n❌ ОШИБКА {response.status_code}:")
    print(response.text)
    if response.status_code == 404:
        print("\n💡 ДЕЙСТВИЕ: Модель не активирована в этом каталоге.")
        print("1. Откройте ссылку:")
        print(f"https://console.yandex.cloud/folders/{FOLDER_ID}/yandex-ai-studio")
        print("2. Нажмите большую кнопку 'Включить YandexGPT' или 'Попробовать'.")
        print("3. Напишите любое сообщение в тестовом чате (это активирует сервис).")
        print("4. Запустите этот скрипт снова.")
