import json

import streamlit as st

from database.auth import get_family_by_id, get_user_by_id
from database.database import get_db
from database.family_manager import get_family_members
from database.models import DiagnosticResult, StudyPlan, TopicProgress


def show_dashboard():
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    user = get_user_by_id(user_id)
    family = get_family_by_id(user.family_id)
    db = get_db()

    st.title(f"🏠 Привет, {user.display_name}!")
    st.subheader(f"Семья: {family.name}")

    # 🆕 Получаем реальные данные из БД
    # 1. Уровень из диагностики
    diagnostic = db.query(DiagnosticResult).filter(DiagnosticResult.user_id == user_id).first()
    level = diagnostic.detected_level if diagnostic else "Не определен"
    level_names = {
        "A0": "Начинающий", "A1": "Beginner", "A2": "Elementary",
        "B1": "Intermediate", "B2": "Upper-Intermediate"
    }
    display_level = level_names.get(level, level) if level != "Не определен" else "Пройдите диагностику"

    # 2. Количество завершенных тем
    completed_topics = db.query(TopicProgress).filter(
        TopicProgress.user_id == user_id,
        TopicProgress.status == "completed"
    ).count()

    # 3. Ближайшая цель из плана (если есть)
    study_plan = db.query(StudyPlan).filter(StudyPlan.user_id == user_id).first()
    next_goal = "Пройти входное тестирование"
    if study_plan and study_plan.plan_json:
        try:
            plan_data = json.loads(study_plan.plan_json)
            weeks = plan_data.get("weeks", [])
            if weeks:
                # Берем первую тему из первой недели как ближайшую цель
                first_week_topics = weeks[0].get("topics", [])
                if first_week_topics:
                    next_goal = f"Изучить: {first_week_topics[0]}"
        except (json.JSONDecodeError, KeyError, IndexError):
            next_goal = "Продолжить обучение по плану"

    # Отображаем метрики
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🎯 Ваш уровень", display_level)

    with col2:
        st.metric("📚 Тем пройдено", f"{completed_topics}")

    with col3:
        st.metric("📖 Ближайшая цель", next_goal[:25] + "..." if len(next_goal) > 25 else next_goal)

    st.markdown("---")

    st.markdown("### 🚀 Быстрые действия")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📚 Начать урок", use_container_width=True, type="primary"):
            st.session_state["navigate_to"] = "lessons"
            st.rerun()

    with col2:
        if st.button("🎯 Пройти диагностику", use_container_width=True):
            st.session_state["navigate_to"] = "diagnostic"
            st.rerun()

    st.markdown("---")

    # Показываем участников семьи для admin
    if user.role == "admin":
        st.markdown("### 👨‍👩‍👧‍👦 Участники семьи")
        members = get_family_members(user.family_id)

        for member in members:
            role_emoji = (
                "👑" if member.role == "admin" else "👤" if member.role == "member" else "👦"
            )
            st.write(f"{role_emoji} **{member.display_name}** ({member.email})")
