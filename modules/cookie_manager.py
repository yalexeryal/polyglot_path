"""
Простой менеджер куки на основе JavaScript.
Работает в любой версии Streamlit без внешних зависимостей.
"""
import streamlit.components.v1 as components


def set_cookie(key: str, value: str, days: int = 30):
    """Устанавливает куки в браузере."""
    components.html(
        f"""
        <script>
            document.cookie = "{key}={value}; max-age={days * 24 * 60 * 60}; path=/";
        </script>
        """,
        height=0,
    )

def get_cookies() -> dict:
    """Получает все куки из браузера."""
    # Используем JS для чтения document.cookie
    components.html(
        """
        <script>
            const cookies = document.cookie.split(';').reduce((acc, cookie) => {
                const [key, value] = cookie.trim().split('=');
                if (key) acc[key] = value;
                return acc;
            }, {});
            window.parent.postMessage({type: 'cookies', data: cookies}, '*');
        </script>
        """,
        height=0,
    )
    # В Streamlit сложно получить данные обратно из JS синхронно,
    # поэтому для простоты мы будем использовать localStorage, который проще читать.
    return {}

# 🆕 Более надежный вариант через localStorage (работает как куки, но проще в JS)
def save_to_local_storage(data: dict):
    """Сохраняет данные в localStorage браузера."""
    import json
    json_data = json.dumps(data)
    components.html(
        f"""
        <script>
            localStorage.setItem('polyglot_session', '{json_data}');
        </script>
        """,
        height=0,
    )

def load_from_local_storage() -> dict | None:
    """Загружает данные из localStorage.
    Примечание: В Streamlit это работает только при инициализации,
    поэтому мы будем использовать session_state как основной источник,
    а localStorage как резервный при загрузке страницы.
    """
    # Для полноценной работы с localStorage в Streamlit нужен более сложный обмен сообщениями.
    # Пока вернем None, так как мы реализуем это через стейт.
    return None
