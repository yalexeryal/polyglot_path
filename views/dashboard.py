import streamlit as st

from database.auth import get_family_by_id, get_user_by_id
from database.family_manager import get_family_members


def show_dashboard():
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    user = get_user_by_id(user_id)
    family = get_family_by_id(user.family_id)

    st.title(f"🏠 Привет, {user.display_name}!")
    st.subheader(f"Семья: {family.name}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🔥 Streak", "0 дней")

    with col2:
        st.metric("📚 Уроков пройдено", "0")

    with col3:
        st.metric("📖 Слов изучено", "0")

    st.markdown("---")

    st.markdown("### 🎯 Быстрые действия")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📚 Начать урок", use_container_width=True):
            st.info("Функция в разработке")

    with col2:
        if st.button("🎯 Тренировка слов", use_container_width=True):
            st.info("Функция в разработке")

    with col3:
        if st.button("📖 Словарь", use_container_width=True):
            st.info("Функция в разработке")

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
