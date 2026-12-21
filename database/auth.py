from werkzeug.security import generate_password_hash, check_password_hash
from database.database import get_db
from database.models import User, Family
from datetime import datetime, timedelta
import secrets


def register_user(email: str, password: str, display_name: str,
                  family_name: str, max_members: int = 5) -> dict:
    """Регистрация нового пользователя и создание семьи"""
    db = get_db()

    # Проверяем, существует ли email
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        return {'success': False, 'error': 'Email уже зарегистрирован'}

    # Создаем семью
    family = Family(
        name=family_name,
        max_members=max_members,
        current_members=1,
        invite_code=generate_invite_code(),
        invite_code_expires=datetime.utcnow() + timedelta(days=7)
    )
    db.add(family)
    db.flush()  # Получаем ID семьи

    # Создаем пользователя (админ)
    user = User(
        family_id=family.id,
        email=email,
        password_hash=generate_password_hash(password),
        display_name=display_name,
        role='admin',
        status='active'
    )
    db.add(user)
    db.flush()

    # Обновляем created_by в семье
    family.created_by = user.id

    db.commit()

    return {
        'success': True,
        'user_id': user.id,
        'family_id': family.id,
        'invite_code': family.invite_code
    }


def login_user(email: str, password: str) -> dict:
    """Вход пользователя"""
    db = get_db()

    user = db.query(User).filter(User.email == email).first()

    if not user:
        return {'success': False, 'error': 'Пользователь не найден'}

    if user.status != 'active':
        return {'success': False, 'error': 'Аккаунт неактивен'}

    if not check_password_hash(user.password_hash, password):
        return {'success': False, 'error': 'Неверный пароль'}

    # Обновляем last_active
    user.last_active = datetime.utcnow()
    db.commit()

    return {
        'success': True,
        'user_id': user.id,
        'family_id': user.family_id,
        'role': user.role,
        'display_name': user.display_name
    }


def join_family(email: str, password: str, display_name: str,
                invite_code: str, role: str = 'member') -> dict:
    """Присоединение к существующей семье"""
    db = get_db()

    # Проверяем код приглашения
    family = db.query(Family).filter(
        Family.invite_code == invite_code,
        Family.invite_code_expires > datetime.utcnow()
    ).first()

    if not family:
        return {'success': False, 'error': 'Недействительный код приглашения'}

    if family.invite_code_uses >= family.invite_code_max_uses:
        return {'success': False, 'error': 'Лимит участников достигнут'}

    if family.current_members >= family.max_members:
        return {'success': False, 'error': 'Семья заполнена'}

    # Проверяем email
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        return {'success': False, 'error': 'Email уже зарегистрирован'}

    # Создаем пользователя
    user = User(
        family_id=family.id,
        email=email,
        password_hash=generate_password_hash(password),
        display_name=display_name,
        role=role,
        status='active'
    )
    db.add(user)

    # Обновляем счетчики
    family.current_members += 1
    family.invite_code_uses += 1

    db.commit()

    return {
        'success': True,
        'user_id': user.id,
        'family_id': family.id
    }


def generate_invite_code() -> str:
    """Генерация кода приглашения"""
    return f"FAM-{secrets.token_urlsafe(6).upper()}"


def get_user_by_id(user_id: int) -> User:
    """Получить пользователя по ID"""
    db = get_db()
    return db.query(User).filter(User.id == user_id).first()


def get_family_by_id(family_id: int) -> Family:
    """Получить семью по ID"""
    db = get_db()
    return db.query(Family).filter(Family.id == family_id).first()