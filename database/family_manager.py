from database.database import get_db
from database.models import User, Family, PasswordReset
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import secrets


def get_family_members(family_id: int) -> list:
    """Получить всех членов семьи"""
    db = get_db()
    return db.query(User).filter(
        User.family_id == family_id,
        User.status == 'active'
    ).all()


def reset_password_by_admin(admin_id: int, user_id: int) -> dict:
    """Сброс пароля администратором"""
    db = get_db()

    # Проверяем, что admin действительно админ
    admin = db.query(User).filter(User.id == admin_id).first()
    if not admin or admin.role != 'admin':
        return {'success': False, 'error': 'Нет прав'}

    # Проверяем, что пользователь из той же семьи
    user = db.query(User).filter(User.id == user_id).first()
    if not user or user.family_id != admin.family_id:
        return {'success': False, 'error': 'Пользователь не найден'}

    # Генерируем временный пароль
    temp_password = f"Temp-{secrets.token_urlsafe(8)}"

    # Создаем запись о сбросе
    reset = PasswordReset(
        user_id=user_id,
        temp_password_hash=generate_password_hash(temp_password),
        created_by_admin_id=admin_id,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
    db.add(reset)

    # Обновляем пароль пользователя
    user.password_hash = generate_password_hash(temp_password)

    db.commit()

    return {
        'success': True,
        'temp_password': temp_password
    }


def delete_user_account(user_id: int) -> dict:
    """Удаление аккаунта пользователем"""
    db = get_db()

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {'success': False, 'error': 'Пользователь не найден'}

    # Если это child, проверяем согласие родителя
    if user.role == 'child':
        # Логика запроса согласия родителя (упрощенно)
        pass

    # Помечаем как удаленный
    user.status = 'deleted'
    user.deleted_at = datetime.utcnow()

    # Уменьшаем счетчик в семье
    family = db.query(Family).filter(Family.id == user.family_id).first()
    if family:
        family.current_members -= 1

    db.commit()

    return {'success': True}


def update_user_role(admin_id: int, user_id: int, new_role: str) -> dict:
    """Изменение роли пользователя"""
    db = get_db()

    admin = db.query(User).filter(User.id == admin_id).first()
    if not admin or admin.role != 'admin':
        return {'success': False, 'error': 'Нет прав'}

    user = db.query(User).filter(User.id == user_id).first()
    if not user or user.family_id != admin.family_id:
        return {'success': False, 'error': 'Пользователь не найден'}

    user.role = new_role
    db.commit()

    return {'success': True}


def regenerate_invite_code(family_id: int) -> dict:
    """Генерация нового кода приглашения"""
    db = get_db()

    family = db.query(Family).filter(Family.id == family_id).first()
    if not family:
        return {'success': False, 'error': 'Семья не найдена'}

    family.invite_code = f"FAM-{secrets.token_urlsafe(6).upper()}"
    family.invite_code_expires = datetime.utcnow() + timedelta(days=7)
    family.invite_code_uses = 0

    db.commit()

    return {
        'success': True,
        'invite_code': family.invite_code,
        'expires_at': family.invite_code_expires
    }
