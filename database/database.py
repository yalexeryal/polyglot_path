from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from database.models import Base

DATABASE_URL = 'sqlite:///polyglot.db'

engine = create_engine(
    DATABASE_URL,
    connect_args={'check_same_thread': False},
    pool_pre_ping=True
)


# Включаем WAL mode для лучшей производительности SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Создает все таблицы в базе данных"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Получить сессию базы данных"""
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()