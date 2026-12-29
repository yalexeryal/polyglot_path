"""
Экран "Комната урока" — прохождение тем из учебников с улучшенным UI.
"""

from datetime import datetime

import streamlit as st

from database.database import get_db
from database.models import TopicProgress
from modules.ai_service import check_all_exercise_answers
from modules.textbook_loader import list_available_topics, load_topic


def show_lesson_room():
    """Главная функция страницы уроков с фильтрацией и поиском."""
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    st.title("📚 Комната урока")

    topics = list_available_topics()
    if not topics:
        st.warning("Пока нет доступных тем. Добавьте JSON-файлы в папку data/textbooks/classic/")
        return

    # Если тема выбрана, показываем пошаговый урок
    if "current_topic" in st.session_state:
        _show_topic_lesson(user_id, st.session_state.current_topic)
    else:
        # 🆕 Панель фильтров и поиска
        st.markdown("### 🔍 Найти урок")

        col1, col2 = st.columns([1, 2])

        with col1:
            # Фильтр по учебнику (папке)
            textbooks = sorted(list(set(t["textbook_id"] for t in topics)))
            selected_textbook = st.selectbox("Учебник:", options=["Все"] + textbooks)

        with col2:
            # Поиск по названию
            search_query = st.text_input("Поиск по названию:", placeholder="Например: Module 1 или Past Simple")

        # Применяем фильтры
        filtered_topics = topics
        if selected_textbook != "Все":
            filtered_topics = [t for t in filtered_topics if t["textbook_id"] == selected_textbook]

        if search_query:
            filtered_topics = [t for t in filtered_topics if search_query.lower() in t["title"].lower()]

        st.markdown("---")
        st.markdown(f"### Найдено тем: {len(filtered_topics)}")

        # Отображаем отфильтрованный список
        if not filtered_topics:
            st.info("Темы не найдены. Попробуйте изменить фильтр.")
        else:
            for topic_info in filtered_topics:
                with st.container(border=True):
                    col1, col2, col3 = st.columns([3, 1, 1])

                    with col1:
                        st.markdown(f"**{topic_info['title']}**")
                        st.caption(f"Уровень: {topic_info['level']} | Упражнений: {topic_info['exercises_count']}")

                    with col2:
                        progress = _get_user_progress(user_id, topic_info["textbook_id"], topic_info["topic_id"])
                        if progress:
                            st.metric("Прогресс", f"{progress.score}%")
                        else:
                            st.caption("Не начато")

                    with col3:
                        if st.button("📖 Начать", key=f"start_{topic_info['topic_id']}", use_container_width=True):
                            st.session_state.current_topic = {
                                "textbook_id": topic_info["textbook_id"],
                                "topic_id": topic_info["topic_id"],
                            }
                            st.session_state.lesson_step = "theory"
                            st.session_state.exercise_answers = {}
                            st.rerun()


def _get_user_progress(user_id: int, textbook_id: str, topic_id: str):
    """Получает прогресс пользователя по теме."""
    db = get_db()
    return db.query(TopicProgress).filter(
        TopicProgress.user_id == user_id,
        TopicProgress.textbook_id == textbook_id,
        TopicProgress.topic_id == topic_id
    ).first()


def _show_step_progress(current_step: str):
    """Отображает визуальный прогресс-бар шагов урока."""
    steps = ["theory", "exercises", "results"]
    step_names = {"theory": "📚 Теория", "exercises": "✍️ Упражнения", "results": "✅ Результаты"}

    current_index = steps.index(current_step)

    cols = st.columns(len(steps))
    for i, step_key in enumerate(steps):
        with cols[i]:
            if i < current_index:
                st.success(step_names[step_key], icon="✅")
            elif i == current_index:
                st.info(step_names[step_key], icon="🔹")
            else:
                st.caption(step_names[step_key])


def _show_topic_lesson(user_id: int, topic_info: dict):
    """Показывает урок по выбранной теме."""
    topic_data = load_topic(topic_info["textbook_id"], topic_info["topic_id"])

    if not topic_data:
        st.error("Не удалось загрузить тему")
        if st.button("← Назад к списку тем"):
            del st.session_state.current_topic
            st.rerun()
        return

    st.markdown(f"## 📖 {topic_data['metadata']['title']}")
    st.caption(f"Источник: {topic_data['metadata']['source']}")

    # 🆕 Визуальный прогресс-бар шагов
    _show_step_progress(st.session_state.get("lesson_step", "theory"))

    st.markdown("---")

    # Инициализируем шаг, если его нет
    if "lesson_step" not in st.session_state:
        st.session_state.lesson_step = "theory"
    if "exercise_answers" not in st.session_state:
        st.session_state.exercise_answers = {}

    step = st.session_state.lesson_step

    # Пошаговая навигация
    if step == "theory":
        _show_theory(topic_data)
    elif step == "exercises":
        _show_exercises(user_id, topic_data)
    elif step == "results":
        _show_results(user_id, topic_data)


def _show_theory(topic_data: dict):
    """Показывает теоретический материал."""
    st.markdown("### 📚 Грамматические правила")
    for i, rule in enumerate(topic_data.get("grammar_rules", []), 1):
        st.markdown(f"**{i}.** {rule}")

    st.markdown("---")
    st.markdown("### 🔤 Словарь для изучения")
    vocab = topic_data.get("vocabulary", [])
    if vocab:
        import streamlit.components.v1 as components

        cols = st.columns(2)
        for i, word in enumerate(vocab):
            with cols[i % 2], st.container(border=True):
                phonetic = word.get("phonetic", "")
                st.markdown(f"🇬🇧 **{word['en']}** `{phonetic}`")
                st.markdown(f"🇷🇺 *{word['ru']}*")

                # 🆕 Используем JavaScript SpeechSynthesis для воспроизведения
                clean_word = word['en'].replace("'", "\\'")

                html_code = f"""
                    <button onclick="speak('{clean_word}')" style="
                        background: none;
                        border: 1px solid #ddd;
                        border-radius: 50%;
                        width: 30px;
                        height: 30px;
                        cursor: pointer;
                        margin-top: 5px;">
                        🔊
                    </button>
                    <script>
                        function speak(text) {{
                            const utterance = new SpeechSynthesisUtterance(text);
                            utterance.lang = 'en-US';
                            utterance.rate = 0.9;
                            window.speechSynthesis.cancel();
                            window.speechSynthesis.speak(utterance);
                        }}
                    </script>
                    """
                components.html(html_code, height=50, scrolling=False)

    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("← К списку тем"):
            for key in ["current_topic", "lesson_step", "exercise_answers"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
    with col2:
        if st.button("Перейти к упражнениям →", type="primary"):
            st.session_state.lesson_step = "exercises"
            st.session_state.exercise_answers = {}
            st.rerun()


def _show_exercises(user_id: int, topic_data: dict):
    """Показывает упражнения для выполнения."""

    # 🆕 Кнопка выхода доступна на каждом шаге
    if st.button("← К списку тем"):
        for key in ["current_topic", "lesson_step", "exercise_answers"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

    exercises = topic_data.get("exercises", [])
    if not exercises:
        st.warning("В этой теме нет упражнений")
        return

    st.markdown("### ✍️ Упражнения")
    st.info("Введите пропущенное слово или полную форму ответа. Регистр не важен.")

    for i, exercise in enumerate(exercises, 1):
        st.markdown(f"#### Упражнение {i}: {exercise['instruction']}")

        for j, sentence in enumerate(exercise.get("sentences", []), 1):
            question_key = f"ex_{exercise['id']}_{j}"
            display_text = sentence["text"].replace("(", "___ (").replace(")", ")")
            st.markdown(f"**{j}.** {display_text}")

            answer = st.text_input(
                "Ваш ответ:",
                key=question_key,
                placeholder="Введите ответ...",
                value=st.session_state.exercise_answers.get(question_key, "")
            )
            st.session_state.exercise_answers[question_key] = answer.strip()

        st.markdown("---")

    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("← К теории"):
            st.session_state.lesson_step = "theory"
            st.rerun()
    with col2:
        if st.button("✅ Проверить ответы", type="primary"):
            st.session_state.lesson_step = "results"
            st.rerun()


def _show_results(user_id: int, topic_data: dict):
    """Показывает результаты выполнения упражнений с проверкой через ИИ."""
    st.markdown("### ✅ Результаты")

    exercises = topic_data.get("exercises", [])
    answers = st.session_state.get("exercise_answers", {})

    if not answers or not any(answers.values()):
        st.warning("Вы ещё не заполнили ни одного ответа.")
        if st.button("← Вернуться к упражнениям"):
            st.session_state.lesson_step = "exercises"
            st.rerun()
        return

    # Показываем индикатор загрузки, пока ИИ проверяет
    with st.spinner("🤖 ИИ проверяет ваши ответы... Это может занять несколько секунд."):
        ai_results = check_all_exercise_answers(user_id, exercises, answers)

    use_simple_check = not ai_results

    correct_count = 0
    total_count = 0

    for exercise in exercises:
        st.markdown(f"#### {exercise['instruction']}")
        for j, sentence in enumerate(exercise.get("sentences", []), 1):
            question_key = f"ex_{exercise['id']}_{j}"
            user_answer = answers.get(question_key, "").strip()
            correct_answer = sentence["answer"]
            total_count += 1

            if use_simple_check:
                is_correct = user_answer.lower() == correct_answer.lower()
                feedback = "Правильно!" if is_correct else f"Правильный ответ: {correct_answer}"
            else:
                ai_result = next((r for r in ai_results if r.get("key") == question_key), None)
                if ai_result:
                    is_correct = ai_result.get("is_correct", False)
                    feedback = ai_result.get("feedback", "Нет комментария")
                else:
                    is_correct = user_answer.lower() == correct_answer.lower()
                    feedback = f"Правильный ответ: {correct_answer}"

            if is_correct:
                correct_count += 1
                st.success(f"✅ **{sentence['text']}**\n   *Ваш ответ:* {user_answer or '(пусто)'}\n   *{feedback}*")
            else:
                st.error(f"❌ **{sentence['text']}**\n   *Ваш ответ:* {user_answer or '(пусто)'}\n   *{feedback}*")

        st.markdown("---")

    score = int(correct_count / total_count * 100) if total_count > 0 else 0

    st.markdown("---")
    st.markdown(f"### 📊 Ваш результат: **{correct_count}/{total_count}** ({score}%)")

    _save_progress(user_id, topic_data, score)

    if score >= 80:
        st.success("🎉 Отлично! Вы хорошо усвоили материал!")
    elif score >= 60:
        st.info("👍 Хороший результат! Продолжайте практиковаться.")
    else:
        st.warning("📚 Рекомендуем повторить теорию и попробовать ещё раз.")

    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("← К упражнениям"):
            st.session_state.lesson_step = "exercises"
            st.rerun()
    with col2:
        if st.button("🔄 Заново"):
            st.session_state.lesson_step = "theory"
            st.session_state.exercise_answers = {}
            st.rerun()
    with col3:
        if st.button("← К списку тем", type="primary"):
            for key in ["current_topic", "lesson_step", "exercise_answers"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()


def _save_progress(user_id: int, topic_data: dict, score: int):
    """Сохраняет прогресс пользователя в БД."""
    db = get_db()
    try:
        progress = db.query(TopicProgress).filter(
            TopicProgress.user_id == user_id,
            TopicProgress.textbook_id == topic_data["metadata"]["textbook_id"],
            TopicProgress.topic_id == topic_data["metadata"]["topic_id"]
        ).first()

        if not progress:
            progress = TopicProgress(
                user_id=user_id,
                textbook_id=topic_data["metadata"]["textbook_id"],
                topic_id=topic_data["metadata"]["topic_id"]
            )
            db.add(progress)

        progress.score = score
        progress.status = "completed" if score >= 60 else "in_progress"
        progress.completed_at = datetime.utcnow()
        progress.last_accessed = datetime.utcnow()

        db.commit()
    except Exception as e:
        db.rollback()
        st.error(f"Ошибка сохранения прогресса: {e}")
