import streamlit as st
from database.auth import get_user_by_id, get_family_by_id
from database.family_manager import (
    get_family_members,
    reset_password_by_admin,
    regenerate_invite_code,
    update_user_role
)


def show_family_page():
    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("Необходимо войти в систему")
        return

    user = get_user_by_id(user_id)

    if user.role != 'admin':
        st.error("Только администратор может управлять семьей")
        return

    family = get_family_by_id(user.family_id)

    st.title("👨‍👩‍👧‍👦 Управление семьей")

    st.markdown(f"**Название:** {family.name}")
    st.markdown(f"**Участников:** {family.current_members} / {family.max_members}")

    st.markdown("---")

    # Код приглашения
    st.markdown("### 🔑 Код приглашения")
    st.code(family.invite_code, language=None)
    st.caption(f"Действителен до: {family.invite_code_expires.strftime('%d.%m.%Y %H:%M')}")

    if st.button("🔄 Сгенерировать новый код"):
        result = regenerate_invite_code(family.id)
        if result['success']:
            st.success("Новый код сгенерирован!")
            st.rerun()

    st.markdown("---")

    # Участники
    st.markdown("### 👥 Участники")
    members = get_family_members(family.id)

    for member in members:
        with st.expander(f"{member.display_name} ({member.email})"):
            st.write(f"**Роль:** {member.role}")
            st.write(f"**Язык:** {member.target_language}")
            st.write(f"**Статус:** {member.status}")

            if member.id != user.id:  # Не показываем кнопки для самого админа
                col1, col2, col3 = st.columns(3)

                with col1:
                    new_role = st.selectbox(
                        "Изменить роль",
                        options=["member", "child"],
                        key=f"role_{member.id}"
                    )
                    if st.button("Сохранить роль", key=f"save_role_{member.id}"):
                        result = update_user_role(user.id, member.id, new_role)
                        if result['success']:
                            st.success("Роль обновлена!")
                            st.rerun()

                with col2:
                    if st.button("🔑 Сбросить пароль", key=f"reset_{member.id}"):
                        result = reset_password_by_admin(user.id, member.id)
                        if result['success']:
                            st.success(f"Временный пароль: {result['temp_password']}")
                            st.info("Передайте пароль участнику лично")

                with col3:
                    if st.button("🗑️ Удалить", key=f"delete_{member.id}"):
                        st.warning("Функция в разработке")
                        