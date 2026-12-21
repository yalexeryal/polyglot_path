"""
Сервис для работы с ИИ-провайдером (OpenRouter).
Реализует многоуровневую логику выбора API-ключа.
"""

from openai import OpenAI
from config.settings import settings
from config.security import decrypt_api_key
from database.database import get_db
from database.models import User, Family


def get_api_key_for_user(user_id: int) -> tuple[str, str]:
    """
    Определяет, какой API-ключ использовать для конкретного пользователя.

    Приоритет:
    1. Личный ключ пользователя (если включен)
    2. Семейный ключ (от админа)
    3. Ключ из переменных окружения (.env)

    Returns:
        tuple: (api_key, source) где source = 'personal' | 'family' | 'env'
    """
    db = get_db()

    # 1. Проверяем личный ключ пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if user and user.use_personal_key and user.personal_openrouter_key:
        decrypted = decrypt_api_key(user.personal_openrouter_key)
        if decrypted:
            return decrypted, 'personal'

    # 2. Проверяем семейный ключ
    if user:
        family = db.query(Family).filter(Family.id == user.family_id).first()
        if family and family.openrouter_api_key:
            decrypted = decrypt_api_key(family.openrouter_api_key)
            if decrypted:
                return decrypted, 'family'

    # 3. Используем ключ из .env
    if settings.OPENROUTER_API_KEY:
        return settings.OPENROUTER_API_KEY, 'env'

    # Ключ не найден
    return "", "none"


def get_ai_client(user_id: int) -> tuple[OpenAI, str, str]:
    """
    Создает клиент OpenAI с правильным API-ключом.

    Returns:
        tuple: (client, model, source)
    """
    api_key, source = get_api_key_for_user(user_id)

    if not api_key:
        raise ValueError(
            "API-ключ не найден. Пожалуйста, укажите ключ OpenRouter "
            "в настройках семьи или в файле .env"
        )

    # Модель берем из настроек (пока единую для всех)
    # В будущем можно хранить модель на уровне пользователя/семьи
    model = settings.OPENROUTER_MODEL

    client = OpenAI(
        base_url=settings.OPENROUTER_BASE_URL,
        api_key=api_key,
    )

    return client, model, source


def check_grammar(user_id: int, user_text: str, context: str) -> str:
    """
    Проверяет грамматические ошибки в тексте пользователя.
    """
    client, model, source = get_ai_client(user_id)

    system_prompt = """Ты опытный, дружелюбный учитель английского языка. 
    Проверяй задания внимательно. Хвали за правильные ответы, мягко указывай 
    на ошибки и кратко объясняй правила на русском языке. 
    Используй Markdown для форматирования."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Контекст задания: {context}\n\nОтветы ученика:\n{user_text}"}
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def generate_lesson(user_id: int, topic: str, weak_spots: list[str]) -> dict:
    """
    Генерирует урок на основе темы и слабых мест ученика.
    """
    client, model, source = get_ai_client(user_id)

    prompt = f"""Ты методист, создающий микро-уроки на 30 минут.

    Тема урока: {topic}
    Слабые места ученика: {', '.join(weak_spots) if weak_spots else 'неизвестны'}

    Создай урок в формате JSON со следующими полями:
    - title: название урока
    - grammar: {{rule: правило на русском, sentences: [5 предложений с пропусками]}}
    - vocabulary: {{words: [5 слов с переводом]}}
    - writing: {{task: задание на письмо}}

    Отвечай ТОЛЬКО валидным JSON, без пояснений."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Ты методист. Отвечай только валидным JSON."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
    )

    import json
    try:
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
        return {"error": "ИИ вернул некорректный JSON"}