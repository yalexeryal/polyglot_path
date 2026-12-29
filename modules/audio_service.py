"""
Сервис для получения аудио произношения английских слов.
"""


def get_audio_url(word: str) -> str | None:
    """
    Возвращает URL аудиофайла через Google Translate TTS.
    """
    if not word:
        return None

    clean_word = word.replace("(", "").replace(")", "").strip()
    # Кодируем пробелы и спецсимволы для URL
    import urllib.parse
    encoded_word = urllib.parse.quote(clean_word)

    return f"https://translate.google.com/translate_tts?ie=UTF-8&tl=en&client=tw-ob&q={encoded_word}"
