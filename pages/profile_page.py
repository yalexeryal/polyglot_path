import streamlit as st
from database.auth import get_user_by_id


def show_profile_page():
    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    user = get_user_by_id(user_id)

    st.title("👤 Профиль")

    st.markdown(f"**Имя:** {user.display_name}")
    st.markdown(f"**Email:** {user.email}")
    st.markdown(f"**Роль:** {user.role}")
    st.markdown(f"**Язык обучения:** {user.target_language}")

    st.markdown("---")

    st.markdown("### 🔑 API-ключ OpenRouter")

    use_personal = st.checkbox(
        "Использовать личный API-ключ",
        value=user.use_personal_key,
        key="use_personal_key"
    )

    if use_personal:
        personal_key = st.text_input(
            "Личный API-ключ",
            value=user.personal_openrouter_key or "",
            type="password",
            key="personal_key"
        )
        st.caption("Этот ключ будет использоваться только для вас")

    st.markdown("---")

    if st.button("🚪 Выйти из аккаунта"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    st.markdown("---")

    if st.button("🗑️ Удалить мой аккаунт", type="secondary"):
        st.warning("Функция в разработке")
        