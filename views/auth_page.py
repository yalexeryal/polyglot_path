import streamlit as st
from streamlit_browser_storage import LocalStorage

from database.auth import get_family_by_id, join_family, login_user, register_user


def show_auth_page():
    st.title("🌍 Polyglot Path")
    st.subheader("Семейное изучение языков")

    tab1, tab2, tab3 = st.tabs(["🔑 Вход", "✨ Регистрация", "👥 Присоединиться к семье"])

    with tab1:
        st.markdown("### Вход в аккаунт")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Пароль", type="password", key="login_password")

        if st.button("Войти", type="primary"):
            if not email or not password:
                st.error("Заполните все поля")
            else:
                result = login_user(email, password)
                if result["success"]:
                    # Сохраняем в session_state
                    st.session_state.user_id = result["user_id"]
                    st.session_state.family_id = result["family_id"]
                    st.session_state.user_role = result["role"]
                    st.session_state.display_name = result["display_name"]

                    # 🆕 Сохраняем в браузерное хранилище (используем метод .set())
                    ls = LocalStorage(key="polyglot_path_session")
                    ls.set("user_id", str(result["user_id"]))
                    ls.set("family_id", str(result["family_id"]))
                    ls.set("user_role", result["role"])
                    ls.set("display_name", result["display_name"])

                    # Получаем имя семьи для отображения в сайдбаре
                    family = get_family_by_id(result["family_id"])
                    if family:
                        ls.set("family_name", family.name)
                        st.session_state.family_name = family.name

                    st.success("Вход выполнен!")
                    st.rerun()
                else:
                    st.error(result["error"])

    with tab2:
        st.markdown("### Создание новой семьи")
        email = st.text_input("Email", key="reg_email")
        password = st.text_input("Пароль", type="password", key="reg_password")
        display_name = st.text_input("Ваше имя", key="reg_name")
        family_name = st.text_input("Название семьи", key="reg_family")
        max_members = st.selectbox(
            "Максимум участников", options=[5, 10, 20], key="reg_max_members"
        )

        if st.button("Создать семью", type="primary"):
            if not all([email, password, display_name, family_name]):
                st.error("Заполните все поля")
            else:
                result = register_user(
                    email=email,
                    password=password,
                    display_name=display_name,
                    family_name=family_name,
                    max_members=max_members,
                )
                if result["success"]:
                    st.success(f"Семья создана! Код приглашения: {result['invite_code']}")
                    st.info("Теперь войдите в аккаунт")
                else:
                    st.error(result["error"])

    with tab3:
        st.markdown("### Присоединение к существующей семье")
        email = st.text_input("Email", key="join_email")
        password = st.text_input("Пароль", type="password", key="join_password")
        display_name = st.text_input("Ваше имя", key="join_name")
        invite_code = st.text_input("Код приглашения", key="join_code")
        role = st.selectbox(
            "Ваша роль",
            options=["member", "child"],
            format_func=lambda x: "Взрослый участник" if x == "member" else "Ребенок",
            key="join_role",
        )

        if st.button("Присоединиться", type="primary"):
            if not all([email, password, display_name, invite_code]):
                st.error("Заполните все поля")
            else:
                result = join_family(
                    email=email,
                    password=password,
                    display_name=display_name,
                    invite_code=invite_code,
                    role=role,
                )
                if result["success"]:
                    st.success("Вы присоединились к семье!")
                    st.info("Теперь войдите в аккаунт")
                else:
                    st.error(result["error"])
