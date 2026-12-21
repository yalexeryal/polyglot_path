# 🌍 Polyglot Path

## Семейное приложение для изучения иностранных языков с AI-репетитором.

## 🚀 Быстрый старт

### Требования

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (рекомендуется) или pip

### Установка uv

**Linux/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Windows:
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Локальный запуск (с uv)
### 1.Клонируйте репозиторий:

```bash
git clone https://github.com/yourusername/polyglot-path.git
cd polyglot-path
```
### 2.Создайте виртуальное окружение и установите зависимости:
```bash
uv venv
uv sync --extra dev
```
## 🔐 Настройка окружения

### 1. Создайте файл `.env`

Скопируйте шаблон:
```bash
cp .env.example .env
```
### Получите API-ключ OpenRouter
- Зарегистрируйтесь на https://openrouter.ai/
- Перейдите в раздел Keys → Create Key
- Скопируйте ключ (начинается с sk-or-v1-...)
### Заполните .env
Откройте .env в текстовом редакторе и укажите:
```
OPENROUTER_API_KEY=sk-or-v1-ваш-ключ
SECRET_KEY=придумайте-сложный-пароль-для-шифрования
```

###  Сгенерируйте SECRET_KEY (опционально, но рекомендуется)
```bash
uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```
#### Скопируйте полученный ключ в `.env` в поле `SECRET_KEY`. 

# 3. Активируйте окружение (опционально, uv run работает и без этого)
# Linux/macOS:
```bash
source .venv/bin/activate
```
# Windows:
```bash
.venv\Scripts\activate
```




# 4. Запустите приложение
```bash
uv run streamlit run app.py
```

### 4.Откройте браузер: http://localhost:8501
#### Локальный запуск (с pip)
Если не хотите использовать uv:

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

pip install -e .
streamlit run app.py
```
## Запуск через Docker
```bash
docker-compose up --build
```
### 4.Откройте: http://localhost:8501

## 🔧  ПОЛЕЗНЫЕ КОМАНДЫ UV
```bash
# Добавить новую зависимость
uv add requests

# Добавить dev-зависимость
uv add --dev pytest

# Удалить зависимость
uv remove requests

# Обновить все зависимости
uv sync --upgrade

# Показать установленные пакеты
uv pip list

# Экспорт в requirements.txt (если нужно)
uv pip freeze > requirements.txt

# Запуск скрипта с зависимостями
uv run python script.py

# Запуск streamlit
uv run streamlit run app.py
```

## 🎨 ПОЛЕЗНЫЕ КОМАНДЫ RUFF
```bash
# Проверка кода
uv run ruff check .

# Автоматическое исправление ошибок
uv run ruff check --fix .

# Форматирование кода
uv run ruff format .

# Проверка конкретного файла
uv run ruff check app.py

# Показать, какие правила нарушены
uv run ruff check --show-files .

# Проверка с игнорированием определенных правил
uv run ruff check --ignore E501 .
```

##🪝 PRE-COMMIT HOOKS (ОПЦИОНАЛЬНО)
Создайте файл **.pre-commit-config.yaml**:
```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.9
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: check-merge-conflict
```

### Установка:
```bash
uv add --dev pre-commit
uv run pre-commit install
```
Теперь при каждом git commit код будет автоматически проверяться и форматироваться.


## 📊 СТРУКТУРА ПРОЕКТА
После инициализации у вас будет:

```
polyglot_path/
│
├── .env                        # 🆕 Реальные секреты (НЕ в Git)
├── .env.example                # 🆕 Шаблон (в Git)
│
├── config/                     # 🆕 Новая папка
│   ├── __init__.py
│   ├── settings.py             # 🆕 Загрузка настроек
│   └── security.py             # 🆕 Шифрование ключей
│
├── modules/
│   └── ai_service.py           # 🆕 Обновлен с логикой приоритетов
│
├── app.py
├── pyproject.toml              # 🆕 Добавлены python-dotenv, cryptography
├── docker-compose.yml          # 🆕 Добавлен env_file
├── pyproject.toml              ✅ Конфигурация проекта
├── uv.lock                     ✅ Lock-файл зависимостей
├── .venv/                      ✅ Виртуальное окружение
│
├── app.py
├── Dockerfile
├── docker-compose.yml
├── .gitignore
├── README.md
│
├── database/
│   ├── __init__.py
│   ├── models.py
│   ├── database.py
│   ├── auth.py
│   └── family_manager.py
│
├── pages/
│   ├── __init__.py
│   ├── auth_page.py
│   ├── dashboard.py
│   ├── family_page.py
│   └── profile_page.py
│
└── data/
    ├── textbooks/
    └── backups/
```
✅ ЧТО ПОЛУЧИЛОСЬ
Теперь у вас современный Python-проект с:
✅ uv — ультрабыстрый менеджер пакетов
✅ ruff — молниеносный линтер и форматтер
✅ pyproject.toml — единый файл конфигурации
✅ Docker — готов к деплою
✅ Pre-commit hooks — автоматическая проверка кода
✅ Dev-зависимости — pytest, ruff для разработки
🚀 СЛЕДУЮЩИЕ ШАГИ
Теперь проверьте, что всё работает:
```bash
# 1. Установите зависимости
uv sync --extra dev

# 2. Проверьте код линтером
uv run ruff check .

# 3. Отформатируйте код
uv run ruff format .

# 4. Запустите приложение
uv run streamlit run app.py
```


## 🛠 Разработка
### Установка dev-зависимостей
```bash
uv sync --extra dev
```

### Линтинг и форматирование
```bash
# Проверка кода
uv run ruff check .

# Автоматическое исправление
uv run ruff check --fix .

# Форматирование
uv run ruff format .
```

### Тестирование
```bash
uv run pytest
```

### Pre-commit hooks (опционально)
```bash
uv pip install pre-commit
uv run pre-commit install
```

## 📋 Возможности
✅ Многопользовательский режим (до 20 участников)
✅ 3 роли: admin/member/child
✅ Родительский контроль
✅ Docker-контейнеризация
✅ SQLite база данных
✅ Современный стек (uv + ruff)

## 🛠 Технологии
- Python 3.11+
- Streamlit
- SQLAlchemy
- SQLite
- uv (менеджер пакетов)
- ruff (линтер и форматтер)
- Docker

## 📞 Поддержка
Если возникли вопросы, создайте issue в репозитории.

## 📄 Лицензия
MIT
