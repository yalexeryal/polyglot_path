"""
Экран входного тестирования и генерации плана обучения.
"""

import streamlit as st

from modules.diagnostic_service import (
    analyze_test_answers,
    generate_study_plan,
    get_diagnostic_questions,
    get_user_diagnostic,
    save_diagnostic_result,
)


def show_diagnostic_page():
    """Главная функция страницы диагностики."""
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    # Проверяем, проходил ли уже пользователь тест
    existing_result = get_user_diagnostic(user_id)

    if existing_result and "show_existing" not in st.session_state:
        _show_existing_results(existing_result)
        return

    # Инициализируем состояние теста
    if "test_stage" not in st.session_state:
        st.session_state.test_stage = "intro"

    # Роутинг по этапам
    if st.session_state.test_stage == "intro":
        _show_intro()
    elif st.session_state.test_stage == "test":
        _show_test()
    elif st.session_state.test_stage == "goals":
        _show_goals()
    elif st.session_state.test_stage == "analyzing":
        _show_analyzing()
    elif st.session_state.test_stage == "results":
        _show_results()
    elif st.session_state.test_stage == "generating_custom_plan":
        _show_generating_custom_plan()
    elif st.session_state.test_stage == "plan":
        _show_plan()


def _show_intro():
    """Вступительный экран."""
    st.title("🎓 Входное тестирование")

    st.markdown("""
    ### Добро пожаловать!

    Чтобы составить для вас персональный план обучения, нам нужно понять:
    - Ваш текущий уровень английского
    - Сильные и слабые стороны
    - Ваши цели и предпочтения

    **Тест займёт 15-20 минут и состоит из 4 частей:**

    1. 📝 **Грамматика** — 20 вопросов с выбором ответа
    2. 📚 **Словарный запас** — 8 вопросов
    3. 📖 **Чтение** — 3 вопроса по текстам
    4. ✍️ **Письмо** — 2 небольших задания

    В конце мы спросим о ваших целях, чтобы настроить план под вас.

    💡 **Совет:** Отвечайте честно, не пользуясь словарём. Так мы точнее определим ваш уровень.
    """)

    if st.button("🚀 Начать тестирование", type="primary", use_container_width=True):
        st.session_state.test_stage = "test"
        st.session_state.test_answers = {}
        st.session_state.test_current_section = "grammar"
        st.session_state.test_current_index = 0
        st.rerun()


def _show_test():
    """Экран прохождения теста."""
    questions = get_diagnostic_questions()
    section = st.session_state.test_current_section
    index = st.session_state.test_current_index

    section_titles = {
        "grammar": ("📝 Грамматика", "grammar"),
        "vocabulary": ("📚 Словарный запас", "vocabulary"),
        "reading": ("📖 Чтение", "reading"),
        "writing": ("✍️ Письмо", "writing"),
    }

    title, key = section_titles[section]
    section_questions = questions[key]

    # Прогресс-бар
    total_questions = sum(
        len(questions[k]) for k in ["grammar", "vocabulary", "reading", "writing"]
    )
    done_questions = (
        sum(
            len(questions[k])
            for k in ["grammar", "vocabulary", "reading", "writing"]
            if k < section
        )
        + index
    )

    st.title(title)
    st.progress(
        done_questions / total_questions, text=f"Вопрос {done_questions + 1} из {total_questions}"
    )

    question = section_questions[index]

    st.markdown(f"### Вопрос {index + 1}")
    st.markdown(f"**{question['text']}**")

    # Разные типы вопросов
    if question.get("type") == "free_text":
        answer = st.text_area(
            "Ваш ответ:",
            height=150,
            key=f"answer_{question['id']}",
            placeholder="Напишите ваш ответ на английском...",
        )
    else:
        answer = st.radio(
            "Выберите ответ:",
            options=question["options"],
            key=f"answer_{question['id']}",
            index=None,
        )

    # Навигация
    col1, col2 = st.columns(2)

    with col1:
        if (index > 0 or section != "grammar") and st.button("← Назад"):
            if index > 0:
                st.session_state.test_current_index -= 1
            else:
                # Переход к предыдущей секции
                sections = ["grammar", "vocabulary", "reading", "writing"]
                current_idx = sections.index(section)
                if current_idx > 0:
                    prev_section = sections[current_idx - 1]
                    st.session_state.test_current_section = prev_section
                    st.session_state.test_current_index = len(questions[prev_section]) - 1
            st.rerun()

    with col2:
        is_last_question = section == "writing" and index == len(section_questions) - 1

        button_label = "Завершить тест →" if is_last_question else "Далее →"

        if st.button(button_label, type="primary"):
            # Сохраняем ответ
            if question.get("type") == "free_text":
                st.session_state.test_answers[question["id"]] = answer
            else:
                if answer is not None:
                    st.session_state.test_answers[question["id"]] = question["options"].index(
                        answer
                    )

            # Переход к следующему вопросу
            if is_last_question:
                st.session_state.test_stage = "goals"
            elif index < len(section_questions) - 1:
                st.session_state.test_current_index += 1
            else:
                # Переход к следующей секции
                sections = ["grammar", "vocabulary", "reading", "writing"]
                current_idx = sections.index(section)
                if current_idx < len(sections) - 1:
                    st.session_state.test_current_section = sections[current_idx + 1]
                    st.session_state.test_current_index = 0

            st.rerun()


def _show_goals():
    """Экран с анкетой целей."""
    questions = get_diagnostic_questions()

    st.title("🎯 Ваши цели")
    st.markdown(
        "Теперь расскажите о ваших целях и предпочтениях. Это поможет настроить план под вас."
    )

    answers = {}
    for q in questions["goals"]:
        answer = st.radio(q["text"], options=q["options"], key=f"goal_{q['id']}")
        answers[q["id"]] = answer

    if st.button("🚀 Перейти к анализу", type="primary", use_container_width=True):
        st.session_state.goals_answers = answers
        st.session_state.test_stage = "analyzing"
        st.rerun()


def _show_analyzing():
    """Экран анализа результатов."""
    st.title("🤖 ИИ анализирует ваши ответы...")

    placeholder = st.empty()

    with placeholder.container():
        st.markdown("### ⏳ Пожалуйста, подождите...")
        st.markdown("""
        - Анализируем ваши ответы на грамматические задания
        - Оцениваем словарный запас
        - Проверяем понимание прочитанного
        - Определяем уровень по шкале CEFR
        - Составляем список сильных и слабых сторон
        - Генерируем персональный план обучения
        """)

        progress = st.progress(0)
        for i in range(100):
            import time

            time.sleep(0.05)
            progress.progress(i + 1)

    # Запускаем анализ
    analysis = analyze_test_answers(st.session_state.test_answers, st.session_state.goals_answers)

    if "error" in analysis:
        st.error(f"❌ Ошибка анализа: {analysis['error']}")
        if st.button("Попробовать снова"):
            st.session_state.test_stage = "goals"
            st.rerun()
        return

    st.session_state.analysis = analysis

    # Генерируем план
    plan = generate_study_plan(
        level=analysis.get("level", "A0"),
        weak_spots=analysis.get("weak_spots", []),
        strong_spots=analysis.get("strong_spots", []),
        goals=st.session_state.goals_answers,
        study_mode=st.session_state.goals_answers.get("goal3", "combined"),
    )

    if "error" in plan:
        st.warning(f"⚠️ Не удалось сгенерировать план: {plan['error']}")
        st.session_state.plan = None
    else:
        st.session_state.plan = plan

    # Сохраняем в БД
    user_id = st.session_state.get("user_id")
    if save_diagnostic_result(
        user_id, st.session_state.test_answers, st.session_state.goals_answers, analysis, plan
    ):
        st.session_state.test_stage = "results"
        st.rerun()
    else:
        st.error("❌ Не удалось сохранить результаты")


def _show_results():
    """Экран результатов тестирования и выбора источника обучения."""
    analysis = st.session_state.get("analysis", {})

    st.title("📊 Ваши результаты")

    # Уровень
    level = analysis.get("level", "A0")
    level_descriptions = {
        "A0": "🌱 Начинающий (полный ноль)",  # 🆕 Исправлена опечатка
        "A1": "🌿 Beginner (начальный)",
        "A2": "🌳 Elementary (базовый)",
        "B1": "🌲 Intermediate (средний)",
        "B2": "🏔️ Upper-Intermediate (выше среднего)",
    }

    st.markdown(f"### Ваш уровень: **{level_descriptions.get(level, level)}**")

    # Баллы
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Грамматика", f"{analysis.get('grammar_score', 0)}/20")
    with col2:
        st.metric("Словарь", f"{analysis.get('vocabulary_score', 0)}/8")
    with col3:
        st.metric("Чтение", f"{analysis.get('reading_score', 0)}/3")
    with col4:
        total = analysis.get("total_score", 0)
        st.metric("Всего", f"{total}/31")

    # Разбор от ИИ
    st.markdown("---")
    st.markdown("### 💬 Разбор от ИИ-методиста")
    st.info(analysis.get("feedback", "Разбор не доступен"))

    # 🆕 Надежное отображение сильных и слабых сторон (защита от строки вместо списка)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✅ Сильные стороны")
        strong_spots = analysis.get("strong_spots", [])
        if isinstance(strong_spots, str):
            strong_spots = [s.strip() for s in strong_spots.split('\n') if s.strip()]
        for spot in strong_spots:
            st.markdown(f"- {spot}")

    with col2:
        st.markdown("### 🎯 Что подтянуть")
        weak_spots = analysis.get("weak_spots", [])
        if isinstance(weak_spots, str):
            weak_spots = [s.strip() for s in weak_spots.split('\n') if s.strip()]
        for spot in weak_spots:
            st.markdown(f"- {spot}")

    # БЛОК ВЫБОРА ИСТОЧНИКА ОБУЧЕНИЯ
    st.markdown("---")
    st.markdown("### 📚 Выберите основной источник для обучения")
    st.caption("Это поможет нам адаптировать темы и упражнения плана под ваши реальные нужды.")

    source_options = {
        "school_enjoy": "🏫 Школьная программа (например, Enjoy English 5 класс)",
        "classic_golitsynsky": "📖 Классические тренажеры (сборник упражнений Голицынского)",
        "self_study": "🎒 Свободное изучение / Самоучитель (общая лексика и грамматика)"
    }

    # Пытаемся взять предпочтение из анкеты, иначе ставим классический по умолчанию
    default_source = st.session_state.goals_answers.get("goal_textbook", "classic_golitsynsky")
    if default_source not in source_options:
        default_source = "classic_golitsynsky"

    selected_source_key = st.radio(
        "Предпочитаемый формат:",
        options=list(source_options.keys()),
        format_func=lambda x: source_options[x],
        index=list(source_options.keys()).index(default_source),
        key="selected_learning_source"
    )

    # Кнопка перехода к генерации
    st.markdown("---")
    if st.button("🚀 Сгенерировать и посмотреть план обучения", type="primary", use_container_width=True):
        st.session_state.selected_source = selected_source_key
        st.session_state.test_stage = "generating_custom_plan"
        st.rerun()


def _show_generating_custom_plan():
    """Промежуточный экран генерации плана на основе выбранного источника."""
    st.title("⏳ Адаптация плана обучения...")
    st.markdown("Мы подбираем конкретные темы из выбранного источника под ваши слабые места...")

    # Имитация задержки для UX
    progress = st.progress(0)
    for i in range(100):
        import time
        time.sleep(0.02)
        progress.progress(i + 1)

    analysis = st.session_state.get("analysis", {})
    source_key = st.session_state.get("selected_source", "classic_golitsynsky")

    # Генерируем план с учетом выбранного источника (передаем его в study_mode)
    plan = generate_study_plan(
        level=analysis.get("level", "A0"),
        weak_spots=analysis.get("weak_spots", []),
        strong_spots=analysis.get("strong_spots", []),
        goals=st.session_state.goals_answers,
        study_mode=source_key,
    )

    if "error" in plan:
        st.error(f"❌ Ошибка генерации плана: {plan['error']}")
        if st.button("🔙 Назад к результатам"):
            st.session_state.test_stage = "results"
            st.rerun()
        return

    st.session_state.plan = plan

    # 🆕 Обновляем запись StudyPlan в БД (так как план изменился)
    import json

    from database.database import get_db
    from database.models import StudyPlan

    user_id = st.session_state.get("user_id")
    db = get_db()

    try:
        plan_record = db.query(StudyPlan).filter(StudyPlan.user_id == user_id).first()
        if plan_record:
            plan_record.plan_json = json.dumps(plan, ensure_ascii=False)
            plan_record.approved_at = None  # Сбрасываем аппрув, так как план новый
        else:
            # Fallback, если записи вдруг нет
            new_plan = StudyPlan(
                user_id=user_id,
                plan_type="custom",
                plan_json=json.dumps(plan, ensure_ascii=False)
            )
            db.add(new_plan)
        db.commit()
    except Exception as e:
        db.rollback()
        st.error(f"Ошибка сохранения плана: {e}")

    # Переходим к показу плана
    st.session_state.test_stage = "plan"
    st.rerun()

def _show_plan():
    """Экран плана обучения."""
    plan = st.session_state.get("plan")

    if not plan:
        st.warning("План обучения не был сгенерирован.")
        if st.button("🔙 К результатам"):
            st.session_state.test_stage = "results"
            st.rerun()
        return

    st.title("📅 Ваш персональный план обучения")

    st.markdown(f"### 🎯 {plan.get('title', 'План обучения')}")
    st.markdown(f"**Главная цель:** {plan.get('goal', 'Не указана')}")

    st.markdown("---")

    # Показываем недели
    weeks = plan.get("weeks", [])

    # Группируем по месяцам
    for month in range(4):
        start_week = month * 4 + 1
        end_week = min((month + 1) * 4, len(weeks))
        month_names = ["📅 Месяц 1", "📅 Месяц 2", "📅 Месяц 3", "📅 Месяц 4"]

        with st.expander(
            f"**{month_names[month]}** (недели {start_week}-{end_week})", expanded=(month == 0)
        ):
            for week_data in weeks[start_week - 1 : end_week]:
                st.markdown(f"#### Неделя {week_data.get('week')}: {week_data.get('title')}")

                topics = week_data.get("topics", [])
                if topics:
                    st.markdown("**Темы:**")
                    for topic in topics:
                        st.markdown(f"- {topic}")

                outcome = week_data.get("outcome", "")
                if outcome:
                    st.markdown(f"**🎯 Результат:** {outcome}")

                st.markdown("---")

    # Финальные кнопки
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Пройти тест заново", use_container_width=True):
            # Сбрасываем состояние
            for key in [
                "test_stage",
                "test_answers",
                "test_current_section",
                "test_current_index",
                "goals_answers",
                "analysis",
                "plan",
            ]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    with col2:
        if st.button(
            "✅ Утвердить план и начать обучение", type="primary", use_container_width=True
        ):
            st.success("🎉 План утверждён! Теперь вы можете начать обучение.")
            st.info("Перейдите на главную страницу, чтобы начать первый урок.")
            # Здесь можно добавить редирект на dashboard


def _show_existing_results(result):
    """Показывает существующие результаты диагностики."""
    st.title("📊 Ваша диагностика")

    st.info("Вы уже проходили входное тестирование.")

    # Показываем краткую сводку
    st.markdown(f"**Ваш уровень:** {result.detected_level}")
    st.markdown(f"**Баллы:** {result.total_score}/31")
    st.markdown(f"**Дата прохождения:** {result.completed_at.strftime('%d.%m.%Y')}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📅 Посмотреть план обучения", use_container_width=True):
            # Загружаем план из БД
            import json

            from database.database import get_db
            from database.models import StudyPlan

            db = get_db()
            plan = db.query(StudyPlan).filter(StudyPlan.user_id == result.user_id).first()

            if plan and plan.plan_json:
                st.session_state.plan = json.loads(plan.plan_json)
                st.session_state.analysis = {
                    "level": result.detected_level,
                    "grammar_score": result.grammar_score,
                    "vocabulary_score": result.vocabulary_score,
                    "reading_score": result.reading_score,
                    "total_score": result.total_score,
                    "weak_spots": json.loads(result.weak_spots_json or "[]"),
                    "strong_spots": json.loads(result.strong_spots_json or "[]"),
                    "feedback": result.ai_feedback,
                }
                st.session_state.test_stage = "plan"
                st.session_state.show_existing = True  # 🆕 ЭТА СТРОКА ИСПРАВЛЯЕТ БАГ
                st.rerun()
            else:
                st.warning(
                    "⚠️ План обучения не найден в базе данных. Попробуйте пройти тест заново."
                )

    with col2:
        if st.button("🔄 Пройти тест заново", use_container_width=True):
            # Сбрасываем состояние, чтобы начать сначала
            for key in [
                "test_stage",
                "test_answers",
                "test_current_section",
                "test_current_index",
                "goals_answers",
                "analysis",
                "plan",
                "show_existing",
            ]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
