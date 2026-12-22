"""
Сервис для входного тестирования и генерации плана обучения.
"""

import json

import requests

from config.settings import settings
from database.database import get_db
from database.models import DiagnosticResult, User

# ============================================================================
# БАНК ВОПРОСОВ ДЛЯ ВХОДНОГО ТЕСТА
# ============================================================================


def get_diagnostic_questions() -> dict:
    """
    Возвращает полный набор вопросов для входного тестирования.
    Всего 33 вопроса: 20 грамматика + 8 словарь + 3 чтение + 2 письмо.
    """
    return {
        "grammar": [
            # Present Simple (5 вопросов)
            {
                "id": "g1",
                "text": "She ___ to school every day.",
                "options": ["go", "goes", "going", "gone"],
                "correct": 1,
            },
            {
                "id": "g2",
                "text": "They ___ not like pizza.",
                "options": ["do", "does", "is", "are"],
                "correct": 0,
            },
            {
                "id": "g3",
                "text": "___ you speak English?",
                "options": ["Do", "Does", "Are", "Is"],
                "correct": 0,
            },
            {
                "id": "g4",
                "text": "My brother ___ football on Sundays.",
                "options": ["play", "plays", "playing", "played"],
                "correct": 1,
            },
            {
                "id": "g5",
                "text": "We ___ live in Moscow.",
                "options": ["doesn't", "don't", "isn't", "aren't"],
                "correct": 1,
            },
            # Past Simple (5 вопросов)
            {
                "id": "g6",
                "text": "I ___ to the cinema yesterday.",
                "options": ["go", "goes", "went", "gone"],
                "correct": 2,
            },
            {
                "id": "g7",
                "text": "She ___ a book last night.",
                "options": ["read", "reads", "readed", "reading"],
                "correct": 0,
            },
            {
                "id": "g8",
                "text": "They ___ TV two days ago.",
                "options": ["watch", "watched", "watching", "watches"],
                "correct": 1,
            },
            {
                "id": "g9",
                "text": "___ you see the match yesterday?",
                "options": ["Do", "Does", "Did", "Was"],
                "correct": 2,
            },
            {
                "id": "g10",
                "text": "He ___ not come to the party.",
                "options": ["do", "does", "did", "was"],
                "correct": 2,
            },
            # Present Continuous (3 вопроса)
            {
                "id": "g11",
                "text": "Look! It ___ now.",
                "options": ["rains", "is raining", "rained", "rain"],
                "correct": 1,
            },
            {
                "id": "g12",
                "text": "They ___ a new project this week.",
                "options": ["do", "does", "are doing", "did"],
                "correct": 2,
            },
            {
                "id": "g13",
                "text": "I ___ a book at the moment.",
                "options": ["read", "reads", "am reading", "reading"],
                "correct": 2,
            },
            # Present Perfect (3 вопроса)
            {
                "id": "g14",
                "text": "I ___ already ___ this film.",
                "options": ["have/seen", "has/seen", "have/see", "did/see"],
                "correct": 0,
            },
            {
                "id": "g15",
                "text": "She ___ never ___ to Paris.",
                "options": ["have/been", "has/been", "has/be", "is/been"],
                "correct": 1,
            },
            {
                "id": "g16",
                "text": "___ you ever ___ sushi?",
                "options": ["Have/eaten", "Has/eaten", "Did/ate", "Do/eat"],
                "correct": 0,
            },
            # Future (2 вопроса)
            {
                "id": "g17",
                "text": "I think it ___ tomorrow.",
                "options": ["rains", "will rain", "is raining", "rained"],
                "correct": 1,
            },
            {
                "id": "g18",
                "text": "We ___ visit our grandparents next weekend.",
                "options": ["are going to", "will", "both a and b", "visited"],
                "correct": 2,
            },
            # Модальные глаголы (2 вопроса)
            {
                "id": "g19",
                "text": "You ___ smoke here. It's forbidden.",
                "options": ["mustn't", "don't have to", "shouldn't to", "can"],
                "correct": 0,
            },
            {
                "id": "g20",
                "text": "___ I help you with your bags?",
                "options": ["Must", "May", "Should", "Would"],
                "correct": 1,
            },
        ],
        "vocabulary": [
            {
                "id": "v1",
                "text": "Как переводится слово 'beautiful'?",
                "options": ["безобразный", "красивый", "большой", "маленький"],
                "correct": 1,
            },
            {
                "id": "v2",
                "text": "Как будет 'книга' по-английски?",
                "options": ["pen", "book", "table", "chair"],
                "correct": 1,
            },
            {
                "id": "v3",
                "text": "Что означает 'to understand'?",
                "options": ["объяснять", "слушать", "понимать", "говорить"],
                "correct": 2,
            },
            {
                "id": "v4",
                "text": "Выберите синоним к слову 'happy':",
                "options": ["sad", "glad", "angry", "tired"],
                "correct": 1,
            },
            {
                "id": "v5",
                "text": "Как переводится 'yesterday'?",
                "options": ["завтра", "сегодня", "вчера", "никогда"],
                "correct": 2,
            },
            {
                "id": "v6",
                "text": "Что означает 'often'?",
                "options": ["редко", "никогда", "часто", "иногда"],
                "correct": 2,
            },
            {
                "id": "v7",
                "text": "Выберите антоним к 'expensive':",
                "options": ["cheap", "rich", "big", "new"],
                "correct": 0,
            },
            {
                "id": "v8",
                "text": "Как будет 'путешествовать'?",
                "options": ["to travel", "to work", "to study", "to sleep"],
                "correct": 0,
            },
        ],
        "reading": [
            {
                "id": "r1",
                "text": "Прочитайте текст:\n\n'My name is Tom. I am 11 years old. I live in London. I have got a sister. Her name is Ann. She is 8 years old. We go to the same school. I like Maths and PE. Ann likes Art and Music.'\n\nСколько лет Тому?",
                "options": ["8", "11", "10", "12"],
                "correct": 1,
            },
            {
                "id": "r2",
                "text": "Продолжите текст из предыдущего вопроса:\n'Ann likes Art and Music. Tom's favourite subjects are...'",
                "options": ["Art and Music", "Maths and PE", "English and History", "Music and PE"],
                "correct": 1,
            },
            {
                "id": "r3",
                "text": "Прочитайте:\n\n'Last summer I went to Spain with my family. We stayed in a small hotel near the beach. The weather was hot and sunny. Every day I swam in the sea and played volleyball.'\n\nГде автор был летом?",
                "options": ["в Италии", "во Франции", "в Испании", "в Греции"],
                "correct": 2,
            },
        ],
        "writing": [
            {
                "id": "w1",
                "text": "Напишите 2-3 предложения о себе на английском (что вы любите, чем занимаетесь).",
                "type": "free_text",
                "min_words": 10,
                "max_words": 30,
            },
            {
                "id": "w2",
                "text": "Опишите свой обычный день (3-5 предложений). Используйте Present Simple.",
                "type": "free_text",
                "min_words": 20,
                "max_words": 60,
            },
        ],
        "goals": [
            {
                "id": "goal1",
                "text": "Какая ваша главная цель в изучении английского?",
                "type": "single_choice",
                "options": [
                    "Для путешествий и общения",
                    "Для работы / карьеры",
                    "Для школы / экзаменов (ОГЭ, ЕГЭ)",
                    "Для общего развития",
                    "Для чтения книг в оригинале",
                ],
            },
            {
                "id": "goal2",
                "text": "Сколько времени вы готовы уделять английскому в день?",
                "type": "single_choice",
                "options": ["15 минут", "30 минут", "1 час", "Более 1 часа"],
            },
            {
                "id": "goal3",
                "text": "Какой формат обучения вам ближе?",
                "type": "single_choice",
                "options": [
                    "Школьная программа (по учебнику)",
                    "Классические тренажеры (упражнения на грамматику)",
                    "Самоучитель (свободное изучение с нуля)",
                    "Комбинированный подход",
                ],
            },
            {
                "id": "goal4",
                "text": "Что для вас важнее?",
                "type": "single_choice",
                "options": [
                    "Грамматика и правила",
                    "Разговорная речь",
                    "Чтение и понимание текстов",
                    "Всё понемногу",
                ],
            },
            {
                "id": "goal5",
                "text": "Как вы планируете заниматься?",
                "type": "single_choice",
                "options": [
                    "Каждый день понемногу",
                    "3-4 раза в неделю",
                    "Только по выходным",
                    "Когда есть настроение",
                ],
            },
        ],
    }


# ============================================================================
# АНАЛИЗ ТЕСТА ЧЕРЕЗ YANDEXGPT
# ============================================================================


def analyze_test_answers(answers: dict, goals: dict) -> dict:
    """
    Отправляет ответы в YandexGPT для определения уровня и слабых мест.

    Args:
        answers: словарь с ответами (ключ — id вопроса, значение — ответ)
        goals: словарь с целями пользователя

    Returns:
        dict: {
            "level": "A0/A1/A2/B1/B2",
            "grammar_score": X,
            "vocabulary_score": X,
            "reading_score": X,
            "writing_score": X,
            "weak_spots": [...],
            "strong_spots": [...],
            "feedback": "подробный разбор"
        }
    """
    questions = get_diagnostic_questions()

    # Подсчитываем баллы по закрытым вопросам
    grammar_score = 0
    for q in questions["grammar"]:
        user_answer = answers.get(q["id"])
        if user_answer is not None and int(user_answer) == q["correct"]:
            grammar_score += 1

    vocabulary_score = 0
    for q in questions["vocabulary"]:
        user_answer = answers.get(q["id"])
        if user_answer is not None and int(user_answer) == q["correct"]:
            vocabulary_score += 1

    reading_score = 0
    for q in questions["reading"]:
        user_answer = answers.get(q["id"])
        if user_answer is not None and int(user_answer) == q["correct"]:
            reading_score += 1

    # Формируем текст для ИИ
    answers_text = "ГРАММАТИКА:\n"
    for i, q in enumerate(questions["grammar"], 1):
        user_ans = answers.get(q["id"], "—")
        correct_ans = q["options"][q["correct"]]
        user_text = q["options"][int(user_ans)] if user_ans != "—" else "пропущено"
        mark = "✅" if user_text == correct_ans else "❌"
        answers_text += f"{i}. {q['text']} Ответ: '{user_text}' {mark}\n"

    answers_text += "\nСЛОВАРЬ:\n"
    for i, q in enumerate(questions["vocabulary"], 1):
        user_ans = answers.get(q["id"], "—")
        correct_ans = q["options"][q["correct"]]
        user_text = q["options"][int(user_ans)] if user_ans != "—" else "пропущено"
        mark = "✅" if user_text == correct_ans else "❌"
        answers_text += f"{i}. {q['text']} Ответ: '{user_text}' {mark}\n"

    answers_text += "\nЧТЕНИЕ:\n"
    for i, q in enumerate(questions["reading"], 1):
        user_ans = answers.get(q["id"], "—")
        correct_ans = q["options"][q["correct"]]
        user_text = q["options"][int(user_ans)] if user_ans != "—" else "пропущено"
        mark = "✅" if user_text == correct_ans else "❌"
        answers_text += f"{i}. {q['text'][:80]}... Ответ: '{user_text}' {mark}\n"

    answers_text += "\nПИСЬМО:\n"
    for i, q in enumerate(questions["writing"], 1):
        user_text = answers.get(q["id"], "пропущено")
        answers_text += f"{i}. Задание: {q['text'][:60]}...\n   Ответ ученика: '{user_text}'\n"

    goals_text = "\n".join([f"- {k}: {v}" for k, v in goals.items()])

    prompt = f"""Ты опытный методист обучения английскому языку. Проанализируй результаты входного тестирования ученика.

РЕЗУЛЬТАТЫ ТЕСТА:
Всего баллов: грамматика {grammar_score}/20, словарь {vocabulary_score}/8, чтение {reading_score}/3.

ДЕТАЛЬНЫЕ ОТВЕТЫ:
{answers_text}

ЦЕЛИ УЧЕНИКА:
{goals_text}

ЗАДАЧА:
1. Определи точный уровень ученика по шкале CEFR (A0, A1, A2, B1, B2).
2. Выдели 3-5 слабых мест (темы, которые нужно подтянуть).
3. Выдели 2-3 сильных стороны.
4. Дай краткий дружеский разбор на русском языке (3-5 предложений).

ОТВЕЧАЙ СТРОГО в формате JSON:
{{
  "level": "A0/A1/A2/B1/B2",
  "weak_spots": ["тема1", "тема2", ...],
  "strong_spots": ["тема1", "тема2", ...],
  "feedback": "дружеский разбор на русском"
}}

ВАЖНО: Только JSON, без пояснений."""

    # Отправляем в YandexGPT
    api_key = settings.YANDEX_API_KEY
    if not api_key:
        return {"error": "API-ключ не настроен"}

    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    headers = {
        "Authorization": f"Api-Key {api_key}",
        "x-folder-id": settings.YANDEX_FOLDER_ID,
        "Content-Type": "application/json",
    }

    data = {
        "modelUri": f"gpt://{settings.YANDEX_FOLDER_ID}/{settings.YANDEX_MODEL}",
        "completionOptions": {"stream": False, "temperature": 0.3, "maxTokens": "1500"},
        "messages": [
            {"role": "system", "text": "Ты методист. Отвечай только валидным JSON."},
            {"role": "user", "text": prompt},
        ],
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        if response.status_code != 200:
            return {"error": f"Ошибка API: {response.status_code}"}

        content = response.json()["result"]["alternatives"][0]["message"]["text"]
        content = content.strip()

        # Очистка от markdown
        if content.startswith("```"):
            parts = content.split("```")
            content = parts[1] if len(parts) > 1 else parts[0]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        analysis = json.loads(content)

        # Добавляем подсчитанные баллы
        analysis["grammar_score"] = grammar_score
        analysis["vocabulary_score"] = vocabulary_score
        analysis["reading_score"] = reading_score
        analysis["total_score"] = grammar_score + vocabulary_score + reading_score

        return analysis

    except Exception as e:
        return {"error": f"Ошибка анализа: {str(e)}"}


# ============================================================================
# ГЕНЕРАЦИЯ ПЛАНА ОБУЧЕНИЯ
# ============================================================================


def generate_study_plan(
    level: str, weak_spots: list, strong_spots: list, goals: dict, study_mode: str
) -> dict:
    """
    Генерирует персональный план обучения на 16 недель.
    """
    goals_text = "\n".join([f"- {k}: {v}" for k, v in goals.items()])
    weak_text = ", ".join(weak_spots) if weak_spots else "не определены"
    strong_text = ", ".join(strong_spots) if strong_spots else "не определены"

    mode_descriptions = {
        "school": "Школьная программа (по учебнику, синхронизация с классом)",
        "self_study": "Самоучитель (свободное изучение с нуля или с текущего уровня)",
        "classic_trainer": "Классические тренажеры (Голицынский, Murphy — упор на грамматику)",
        "combined": "Комбинированный подход (всё понемногу)",
    }
    mode_desc = mode_descriptions.get(study_mode, "Комбинированный подход")

    prompt = f"""Ты опытный методист обучения английскому языку. Составь персональный план обучения на 16 недель (4 месяца).

ПРОФИЛЬ УЧЕНИКА:
- Уровень: {level}
- Слабые места: {weak_text}
- Сильные стороны: {strong_text}
- Режим обучения: {mode_desc}

ЦЕЛИ УЧЕНИКА:
{goals_text}

ЗАДАЧА:
Создай план на 16 недель. Каждая неделя должна содержать:
- Название темы
- 2-3 конкретные подтемы
- Ожидаемый результат

ОТВЕЧАЙ СТРОГО в формате JSON:
{{
  "title": "Название плана",
  "goal": "Главная цель на 16 недель",
  "weeks": [
    {{
      "week": 1,
      "title": "Название недели",
      "topics": ["подтема 1", "подтема 2"],
      "outcome": "Что ученик будет уметь к концу недели"
    }},
    ...
  ]
}}

ВАЖНО:
- План должен быть реалистичным для уровня {level}
- Учитывай слабые места (удели им больше внимания)
- Оперирай на сильные стороны
- Только JSON, без пояснений."""

    api_key = settings.YANDEX_API_KEY
    if not api_key:
        return {"error": "API-ключ не настроен"}

    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    headers = {
        "Authorization": f"Api-Key {api_key}",
        "x-folder-id": settings.YANDEX_FOLDER_ID,
        "Content-Type": "application/json",
    }

    data = {
        "modelUri": f"gpt://{settings.YANDEX_FOLDER_ID}/{settings.YANDEX_MODEL}",
        "completionOptions": {"stream": False, "temperature": 0.5, "maxTokens": "3000"},
        "messages": [
            {"role": "system", "text": "Ты методист. Отвечай только валидным JSON."},
            {"role": "user", "text": prompt},
        ],
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=90)
        if response.status_code != 200:
            return {"error": f"Ошибка API: {response.status_code}"}

        content = response.json()["result"]["alternatives"][0]["message"]["text"]
        content = content.strip()

        if content.startswith("```"):
            parts = content.split("```")
            content = parts[1] if len(parts) > 1 else parts[0]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        return json.loads(content)

    except Exception as e:
        return {"error": f"Ошибка генерации плана: {str(e)}"}


# ============================================================================
# СОХРАНЕНИЕ РЕЗУЛЬТАТОВ В БД
# ============================================================================


def save_diagnostic_result(
    user_id: int, answers: dict, goals: dict, analysis: dict, plan: dict
) -> bool:
    """Сохраняет результаты диагностики и план в БД."""
    from database.models import StudyPlan

    db = get_db()

    try:
        # Сохраняем или обновляем результат диагностики
        result = db.query(DiagnosticResult).filter(DiagnosticResult.user_id == user_id).first()

        if not result:
            result = DiagnosticResult(user_id=user_id)
            db.add(result)

        result.answers_json = json.dumps(answers, ensure_ascii=False)
        result.grammar_score = analysis.get("grammar_score", 0)
        result.vocabulary_score = analysis.get("vocabulary_score", 0)
        result.reading_score = analysis.get("reading_score", 0)
        result.total_score = analysis.get("total_score", 0)
        result.detected_level = analysis.get("level", "A0")
        result.weak_spots_json = json.dumps(analysis.get("weak_spots", []), ensure_ascii=False)
        result.strong_spots_json = json.dumps(analysis.get("strong_spots", []), ensure_ascii=False)
        result.ai_feedback = analysis.get("feedback", "")
        result.goals_json = json.dumps(goals, ensure_ascii=False)
        result.study_mode = goals.get("goal3", "combined")
        result.minutes_per_day = _parse_minutes(goals.get("goal2", "30 минут"))

        # Обновляем уровень пользователя
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.current_level = result.detected_level

        # Сохраняем или обновляем план обучения
        study_plan = db.query(StudyPlan).filter(StudyPlan.user_id == user_id).first()

        if not study_plan:
            study_plan = StudyPlan(user_id=user_id)
            db.add(study_plan)

        study_plan.plan_type = result.study_mode
        study_plan.plan_json = json.dumps(plan, ensure_ascii=False)

        db.commit()
        return True

    except Exception as e:
        db.rollback()
        print(f"Ошибка сохранения: {e}")
        return False


def _parse_minutes(time_str: str) -> int:
    """Преобразует строку времени в минуты."""
    if "15" in time_str:
        return 15
    elif "30" in time_str:
        return 30
    elif "1 час" in time_str:
        return 60
    elif "Более" in time_str:
        return 90
    return 30


def get_user_diagnostic(user_id: int) -> DiagnosticResult:
    """Получает результат диагностики пользователя."""
    db = get_db()
    return db.query(DiagnosticResult).filter(DiagnosticResult.user_id == user_id).first()
