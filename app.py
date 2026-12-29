import streamlit as st
from streamlit_browser_storage import LocalStorage

from database.database import init_db
from views.auth_page import show_auth_page
from views.dashboard import show_dashboard
from views.diagnostic import show_diagnostic_page
from views.family_page import show_family_page
from views.lesson_room import show_lesson_room
from views.profile_page import show_profile_page

# Инициализация БД
init_db()

# Настройки страницы
st.set_page_config(page_title="Polyglot Path", page_icon="🌍", layout="wide")

# 🆕 Инициализация хранилища
ls = LocalStorage(key="polyglot_path_session")

def restore_session_from_storage():
    # 🆕 Используем синтаксис словаря вместо getItem
    user_id = ls.get("user_id")
    if user_id:
        st.session_state.user_id = int(user_id)
        st.session_state.family_id = int(ls.get("family_id", 0))
        st.session_state.user_role = ls.get("user_role", "member")
        st.session_state.display_name = ls.get("display_name", "User")
        st.session_state.family_name = ls.get("family_name", "")

if "user_id" not in st.session_state:
    restore_session_from_storage()

if "user_id" not in st.session_state:
    show_auth_page()
else:
    # Боковая панель с навигацией
    with st.sidebar:
        user_role = st.session_state.get("user_role", "member")
        role_emoji = {"admin": "👑", "member": "👤", "child": "👦"}.get(user_role, "👤")
        role_name = {"admin": "Администратор", "member": "Участник", "child": "Ребенок"}.get(
            user_role, "Участник"
        )

        st.markdown(
            f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 15px; border-radius: 10px; color: white; margin-bottom: 15px;'>
            <div style='font-size: 14px; opacity: 0.9;'>Привет,</div>
            <div style='font-size: 20px; font-weight: bold;'>{st.session_state.get("display_name", "User")}</div>
            <div style='font-size: 12px; margin-top: 5px;'>{role_emoji} {role_name}</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        menu = ["🏠 Главная", "🎓 Диагностика", "📚 Уроки"]
        if user_role == "admin":
            menu.insert(2, "👨‍👩‍👧‍👦 Семья")
        menu.append("👤 Профиль")

        choice = st.radio("Навигация", menu)
        st.markdown("---")
        st.caption(f"Семья: {st.session_state.get('family_name', '')}")

    # Роутинг
    if "navigate_to" in st.session_state:
        nav_target = st.session_state.pop("navigate_to")
        if nav_target == "lessons":
            show_lesson_room()
        elif nav_target == "diagnostic":
            show_diagnostic_page()
    else:
        if choice == "🏠 Главная":
            show_dashboard()
        elif choice == "🎓 Диагностика":
            show_diagnostic_page()
        elif choice == "📚 Уроки":
            show_lesson_room()
        elif choice == "👨‍👩‍👧‍👦 Семья" and user_role == "admin":
            show_family_page()
        elif choice == "👤 Профиль":
            show_profile_page()
