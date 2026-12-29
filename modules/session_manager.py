"""
Менеджер сессии через localStorage браузера.
Работает без внешних зависимостей и совместим с любой версией Streamlit.
"""
import json

import streamlit.components.v1 as components


def save_session_to_browser(data: dict):
    """Сохраняет словарь данных в localStorage браузера."""
    json_data = json.dumps(data)
    # Экранируем кавычки для безопасности JS
    safe_json = json_data.replace('"', '\\"')

    components.html(
        f"""
        <script>
            window.localStorage.setItem('polyglot_session', "{safe_json}");
        </script>
        """,
        height=0,
        width=0,
    )


def get_session_script() -> str:
    """Возвращает JS-код для получения данных из localStorage."""
    return """
    <script>
        const sessionData = window.localStorage.getItem('polyglot_session');
        if (sessionData) {
            window.parent.postMessage({type: 'polyglot_session', data: JSON.parse(sessionData)}, '*');
        }
    </script>
    """
