"""
Сервис для работы с YandexGPT через нативный API.
Используем прямой HTTP-запрос, так как он стабильнее OpenAI-совместимого.
"""

import json

import requests

from config.security import decrypt_api_key
from config.settings import settings
from database.database import get_db
from database.models import Family, User
from modules.answer_checker import AnswerChecker

# Нативный эндпоинт YandexGPT
YANDEX_API_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"


def get_api_key_for_user(user_id: int) -> tuple[str, str]:
    """Определяет API-ключ для пользователя (приоритеты: личный → семейный → .env)."""
    db = get_db()

    # 1. Личный ключ пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if user and user.use_personal_key and user.personal_openrouter_key:
        decrypted = decrypt_api_key(user.personal_openrouter_key)
        if decrypted:
            return decrypted, "personal"

    # 2. Семейный ключ
    if user:
        family = db.query(Family).filter(Family.id == user.family_id).first()
        if family and family.openrouter_api_key:
            decrypted = decrypt_api_key(family.openrouter_api_key)
            if decrypted:
                return decrypted, "family"

    # 3. Ключ из .env (YandexGPT)
    if settings.YANDEX_API_KEY:
        return settings.YANDEX_API_KEY, "env"

    return "", "none"


def _call_yandexgpt(
    api_key: str, messages: list[dict], temperature: float = 0.6, max_tokens: int = 2000
) -> str:
    """
    Внутренняя функция: отправляет запрос к нативному API YandexGPT.

    Args:
        api_key: API-ключ из .env, семьи или личный
        messages: список сообщений в формате [{"role": "user", "text": "..."}]
        temperature: температура генерации (0 = детерминированно, 1 = креативно)
        max_tokens: максимальная длина ответа

    Returns:
        str: текст ответа модели
    """
    headers = {
        "Authorization": f"Api-Key {api_key}",
        "x-folder-id": settings.YANDEX_FOLDER_ID,
        "Content-Type": "application/json",
    }

    data = {
        "modelUri": f"gpt://{settings.YANDEX_FOLDER_ID}/{settings.YANDEX_MODEL}",
        "completionOptions": {
            "stream": False,
            "temperature": temperature,
            "maxTokens": str(max_tokens),
        },
        "messages": messages,
    }

    response = requests.post(YANDEX_API_URL, headers=headers, json=data, timeout=60)

    if response.status_code != 200:
        raise RuntimeError(f"YandexGPT вернул ошибку {response.status_code}: {response.text}")

    result = response.json()
    return result["result"]["alternatives"][0]["message"]["text"]


def check_grammar(user_id: int, user_text: str, context: str) -> str:
    """
    Проверяет грамматику в тексте пользователя.

    Args:
        user_id: ID пользователя (для выбора ключа)
        user_text: текст с ответами ученика
        context: описание задания (тема, правила и т.д.)

    Returns:
        str: разбор ответов с пояснениями на русском
    """
    api_key, source = get_api_key_for_user(user_id)
    if not api_key:
        return "❌ API-ключ не найден. Настройте ключ в .env или в профиле."

    system_prompt = (
        "Ты опытный, дружелюбный учитель английского языка. "
        "Проверяй задания внимательно. Хвали за правильные ответы, "
        "мягко указывай на ошибки и кратко объясняй правила на русском языке. "
        "Используй Markdown для форматирования."
    )

    messages = [
        {"role": "system", "text": system_prompt},
        {"role": "user", "text": f"Контекст задания: {context}\n\nОтветы ученика:\n{user_text}"},
    ]

    return _call_yandexgpt(api_key, messages, temperature=0.3)


def generate_lesson(user_id: int, topic: str, weak_spots: list[str]) -> dict:
    """
    Генерирует урок на основе темы и слабых мест ученика.

    Args:
        user_id: ID пользователя
        topic: тема урока
        weak_spots: список слабых мест ученика

    Returns:
        dict: структура урока в формате JSON
    """
    api_key, source = get_api_key_for_user(user_id)
    if not api_key:
        return {"error": "API-ключ не найден"}

    weak_spots_text = ", ".join(weak_spots) if weak_spots else "неизвестны"

    prompt = f"""Ты методист, создающий микро-уроки на 30 минут.

Тема урока: {topic}
Слабые места ученика: {weak_spots_text}

Создай урок СТРОГО в формате JSON со следующими полями:
{{
  "title": "название урока",
  "grammar": {{"rule": "правило на русском", "sentences": ["предложение с ___", ...]}},
  "vocabulary": {{"words": [{{"en": "word", "ru": "слово"}}, ...]}},
  "writing": {{"task": "задание на письмо"}}
}}

ВАЖНО: Отвечай ТОЛЬКО валидным JSON, без пояснений и markdown-оберток."""

    messages = [
        {"role": "system", "text": "Ты методист. Отвечай ТОЛЬКО валидным JSON, без пояснений."},
        {"role": "user", "text": prompt},
    ]

    content = _call_yandexgpt(api_key, messages, temperature=0.5, max_tokens=1500)

    # Очистка ответа от возможных markdown-оберток
    content = content.strip()
    if content.startswith("```"):
        parts = content.split("```")
        content = parts[1] if len(parts) > 1 else parts[0]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "ИИ вернул некорректный JSON", "raw": content}


def test_connection() -> dict:
    """
    Тестовый запрос к YandexGPT для проверки работоспособности.
    Использует ключ из .env.
    """
    if not settings.YANDEX_API_KEY or not settings.YANDEX_FOLDER_ID:
        return {"success": False, "error": "YANDEX_API_KEY или YANDEX_FOLDER_ID не заданы в .env"}

    try:
        messages = [{"role": "user", "text": "Скажи 'Работает!' одним словом."}]
        response_text = _call_yandexgpt(
            settings.YANDEX_API_KEY, messages, temperature=0, max_tokens=20
        )

        return {
            "success": True,
            "model": settings.YANDEX_MODEL,
            "response": response_text,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}



def check_all_exercise_answers(user_id: int, exercises: list[dict], user_answers: dict[str, str]) -> list[dict]:
    """
    Проверяет ответы: сначала локально через AnswerChecker,
    затем через YandexGPT только для ответов с реальными ошибками.
    """
    api_key, source = get_api_key_for_user(user_id)
    if not api_key:
        return []

    results = []
    questions_for_ai = []
    checker = AnswerChecker()

    # 1. Локальная проверка всех ответов
    for exercise in exercises:
        for j, sentence in enumerate(exercise.get("sentences", []), 1):
            question_key = f"ex_{exercise['id']}_{j}"
            user_ans = user_answers.get(question_key, "").strip()
            correct_ans_str = sentence["answer"]

            check_result = checker.check(user_ans, correct_ans_str)

            if not check_result["needs_ai"]:
                results.append({
                    "key": question_key,
                    "is_correct": check_result["is_correct"],
                    "feedback": check_result["feedback"]
                })
            else:
                questions_for_ai.append({
                    "key": question_key,
                    "instruction": exercise["instruction"],
                    "question": sentence["text"],
                    "user_answer": check_result["user_answer"],
                    "correct_answer": check_result["correct_answer"]
                })

    # 2. Вызов ИИ только для тех ответов, которые не прошли локальную проверку
    if questions_for_ai and api_key:
        prompt = f"""Ты опытный, дружелюбный учитель английского языка для русскоговорящих учеников.
Локальная проверка уже отсеяла ответы, которые верны по смыслу, но имеют ошибки только в регистре или пунктуации.
Тебе приходят только ответы с реальными грамматическими, лексическими ошибками или опечатками.

Твоя задача:
1. Оценить, можно ли засчитать ответ ученика (допускаются синонимы или стандартные сокращения, если смысл сохранен).
2. Если ответ неверный, укажи КОНКРЕТНУЮ ошибку (например: "лишняя -s после does" или "пропущен вопросительный знак").
3. ОБЯЗАТЕЛЬНО напиши правильный вариант ответа в конце фидбека в формате: "Правильно: [правильный ответ]".
4. Кратко объясни правило на русском (1-2 предложения) и упомяни, почему русскоязычные часто допускают именно эту ошибку (например: "В русском языке глаголы не изменяются по лицам так явно, поэтому при вспомогательном глаголе does мы часто по привычке оставляем окончание -s").

Список заданий для проверки:
{json.dumps(questions_for_ai, ensure_ascii=False, indent=2)}

Верни ответ СТРОГО в формате JSON массива объектов:
[
  {{
    "key": "ex_1_1",
    "is_correct": true,
    "feedback": "✅ Засчитано! Допускается такой вариант написания."
  }},
  {{
    "key": "ex_1_2",
    "is_correct": false,
    "feedback": "❌ Есть ошибка: [конкретная ошибка]. Правильно: [правильный ответ]. [Краткое объяснение с упоминанием специфики русского языка]."
  }}
]
ВАЖНО: Отвечай ТОЛЬКО валидным JSON массивом. Никакого текста до или после JSON. Отвечай строго на русском языке."""

        messages = [
            {"role": "system",
             "text": "Ты учитель английского для русскоговорящих. Отвечай ТОЛЬКО валидным JSON массивом строго на русском языке."},
            {"role": "user", "text": prompt}
        ]

        try:
            content = _call_yandexgpt(api_key, messages, temperature=0.1, max_tokens=1000)
            content = content.strip()
            if content.startswith("```"):
                parts = content.split("```")
                content = parts[1] if len(parts) > 1 else parts[0]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()

            ai_results = json.loads(content)
            results.extend(ai_results)

        except Exception as e:
            print(f"AI check failed: {e}")
            for q in questions_for_ai:
                results.append({
                    "key": q["key"],
                    "is_correct": False,
                    "feedback": f"⚠️ Не удалось проверить ответ ИИ. Правильный ответ: {q['correct_answer']}"
                })

    return results
