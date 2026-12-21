"""
Модуль для управления настройками приложения.
Загружает переменные из .env файла и предоставляет их через единый интерфейс.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем .env файл из корня проекта
# Путь: корень_проекта/.env
PROJECT_ROOT = Path(__file__).parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    # Если .env нет, пытаемся загрузить из текущей директории
    load_dotenv()


class Settings:
    """Централизованное хранилище всех настроек приложения."""

    # ИИ-провайдер
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv(
        "OPENROUTER_MODEL",
        "qwen/qwen-2.5-7b-instruct:free"
    )
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # База данных
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///polyglot.db")

    # Безопасность
    SECRET_KEY: str = os.getenv("SECRET_KEY", "default-dev-key-change-me")

    # Приложение
    TIMEZONE: str = os.getenv("TZ", "Europe/Moscow")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Пути
    DATA_DIR: Path = PROJECT_ROOT / "data"
    ASSETS_DIR: Path = PROJECT_ROOT / "assets"
    TEXTBOOKS_DIR: Path = DATA_DIR / "textbooks"

    @classmethod
    def validate(cls) -> list[str]:
        """
        Проверяет, что все обязательные настройки заданы.
        Возвращает список предупреждений (не ошибок).
        """
        warnings = []

        if not cls.OPENROUTER_API_KEY or cls.OPENROUTER_API_KEY == "sk-or-v1-your-key-here":
            warnings.append(
                "⚠️ OPENROUTER_API_KEY не задан. "
                "Получите ключ на https://openrouter.ai/keys и добавьте в .env"
            )

        if cls.SECRET_KEY == "default-dev-key-change-me":
            warnings.append(
                "⚠️ SECRET_KEY использует значение по умолчанию. "
                "Для продакшена сгенерируйте новый ключ."
            )

        return warnings

    @classmethod
    def is_configured(cls) -> bool:
        """Проверяет, готово ли приложение к работе."""
        return bool(cls.OPENROUTER_API_KEY and
                    cls.OPENROUTER_API_KEY != "sk-or-v1-your-key-here")


# Глобальный экземпляр настроек (для удобства импорта)
settings = Settings()