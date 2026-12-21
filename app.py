import streamlit as st
from database.database import init_db
from pages.auth_page import show_auth_page
from pages.dashboard import show_dashboard
from pages.family_page import show_family_page
from pages.profile_page import show_profile_page

# Инициализация БД при первом запуске
init_db()

# Настройки страницы
st.set_page_config(
    page_title="Polyglot Path",
    page_icon="🌍",
    layout="wide"
)

# Проверяем авторизацию
if 'user_id' not in st.session_state:
    show_auth_page()
else:
    # Боковая панель с навигацией
    with st.sidebar:
        st.markdown(f"### 👋 {st.session_state.get('display_name', 'User')}")

        menu = ["🏠 Главная", "👨‍👩‍👧‍👦 Семья", "👤 Профиль"]
        choice = st.radio("Навигация", menu)

        st.markdown("---")
        st.caption(f"Роль: {st.session_state.get('user_role', 'member')}")

    # Роутинг
    if choice == "🏠 Главная":
        show_dashboard()
    elif choice == "👨‍👩‍👧‍👦 Семья":
        show_family_page()
    elif choice == "👤 Профиль":
        show_profile_page()
