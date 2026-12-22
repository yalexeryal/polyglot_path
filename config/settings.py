"""
Модуль для управления настройками приложения.
Загружает переменные из .env файла и предоставляет их через единый интерфейс.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Загружаем .env файл из корня проекта
PROJECT_ROOT = Path(__file__).parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    load_dotenv()


class Settings:
    """Централизованное хранилище всех настроек приложения."""

    # YandexGPT (Основной провайдер)
    YANDEX_API_KEY: str = os.getenv("YANDEX_API_KEY", "")
    YANDEX_FOLDER_ID: str = os.getenv("YANDEX_FOLDER_ID", "")
    YANDEX_MODEL: str = os.getenv("YANDEX_MODEL", "yandexgpt-lite")

    # OpenRouter / OpenAI-совместимый API (Резервный/Опциональный)
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "yandexgpt-lite")
    OPENROUTER_BASE_URL: str = os.getenv(
        "OPENROUTER_BASE_URL", "https://llm.api.cloud.yandex.net/v1/"
    )

    # База данных и безопасность
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///polyglot.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-to-random-string")
    TZ: str = os.getenv("TZ", "Europe/Moscow")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    @classmethod
    def validate(cls) -> list[str]:
        """Проверяет, что все обязательные настройки заданы."""
        warnings = []

        # Проверяем приоритетный YandexGPT
        if not cls.YANDEX_API_KEY:
            warnings.append("⚠️ YANDEX_API_KEY не задан в .env")
        if not cls.YANDEX_FOLDER_ID:
            warnings.append("⚠️ YANDEX_FOLDER_ID не задан в .env")

        # Проверяем секретный ключ
        if cls.SECRET_KEY == "change-me-to-random-string":
            warnings.append(
                "⚠️ SECRET_KEY использует значение по умолчанию. Для продакшена рекомендуется сменить."
            )

        return warnings

    @classmethod
    def is_configured(cls) -> bool:
        """Проверяет, готово ли приложение к работе (достаточно ключей Яндекса)."""
        return bool(cls.YANDEX_API_KEY and cls.YANDEX_FOLDER_ID)


# Глобальный экземпляр настроек
settings = Settings()
