FROM python:3.11-slim AS builder

# Устанавливаем uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# Копируем только файлы зависимостей для кэширования
COPY pyproject.toml uv.lock* ./

# Устанавливаем зависимости (без кода приложения)
RUN uv sync --frozen --no-dev

# Финальный образ
FROM python:3.11-slim

WORKDIR /app

# Копируем установленные зависимости из builder
COPY --from=builder /app/.venv /app/.venv

# Системные зависимости
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Копируем код приложения
COPY . .

# Создание папок для данных
RUN mkdir -p data/textbooks data/backups assets/videos assets/audio

# Добавляем .venv в PATH
ENV PATH="/app/.venv/bin:$PATH"

# Порт Streamlit
EXPOSE 8501

# Healthcheck
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Запуск
ENTRYPOINT ["streamlit", "run", "app.py", \
            "--server.port=8501", \
            "--server.address=0.0.0.0"]