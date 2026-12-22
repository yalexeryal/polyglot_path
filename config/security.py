"""
Модуль для безопасного хранения API-ключей в базе данных.
Используется симметричное шифрование Fernet.
"""

import base64
import hashlib

from cryptography.fernet import Fernet

from config.settings import settings


def _get_fernet() -> Fernet:
    """Получает экземпляр Fernet на основе SECRET_KEY."""
    # Fernet требует 32-байтный ключ в base64
    # Берем хеш от SECRET_KEY и используем его первые 32 байта
    key_hash = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    key_base64 = base64.urlsafe_b64encode(key_hash)
    return Fernet(key_base64)


def encrypt_api_key(plain_key: str) -> str:
    """Шифрует API-ключ для хранения в БД."""
    if not plain_key:
        return ""
    f = _get_fernet()
    encrypted = f.encrypt(plain_key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """Дешифрует API-ключ из БД."""
    if not encrypted_key:
        return ""
    try:
        f = _get_fernet()
        decrypted = f.decrypt(encrypted_key.encode())
        return decrypted.decode()
    except Exception as e:
        # Если дешифровка не удалась (например, сменился SECRET_KEY)
        print(f"⚠️ Ошибка дешифровки ключа: {e}")
        return ""
