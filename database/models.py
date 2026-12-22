from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Family(Base):
    __tablename__ = "families"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    openrouter_api_key = Column(String(200))
    ai_model = Column(String(100), default="qwen/qwen-2.5-7b-instruct:free")
    max_members = Column(Integer, default=5)
    current_members = Column(Integer, default=1)
    invite_code = Column(String(20), unique=True)
    invite_code_expires = Column(DateTime)
    invite_code_uses = Column(Integer, default=0)
    invite_code_max_uses = Column(Integer, default=5)
    deleted_data_retention_days = Column(Integer, default=30)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="family", foreign_keys="User.family_id")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    family_id = Column(Integer, ForeignKey("families.id"))
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    display_name = Column(String(50))
    role = Column(String(20), default="member")  # admin/member/child
    parent_id = Column(Integer, ForeignKey("users.id"))
    privacy_level = Column(String(20), default="medium")  # low/medium/high
    target_language = Column(String(10), default="en")
    native_language = Column(String(10), default="ru")
    current_level = Column(String(10))
    personal_openrouter_key = Column(String(200))
    use_personal_key = Column(Boolean, default=False)
    status = Column(String(20), default="active")  # active/deleted/pending
    deleted_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime)

    family = relationship("Family", back_populates="users", foreign_keys=[family_id])
    parent = relationship("User", remote_side=[id])
    study_plan = relationship("StudyPlan", back_populates="user", uselist=False)
    vocabulary = relationship("Vocabulary", back_populates="user")
    lessons = relationship("Lesson", back_populates="user")
    activity_log = relationship("ActivityLog", back_populates="user")


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    plan_type = Column(String(20))  # school/free
    grade = Column(Integer)
    textbook = Column(String(50))
    textbook_edition = Column(String(20))
    quarter = Column(Integer)
    current_module = Column(Integer)
    current_unit = Column(Integer)
    plan_json = Column(Text)
    approved_at = Column(DateTime)

    user = relationship("User", back_populates="study_plan")


class Vocabulary(Base):
    __tablename__ = "vocabulary"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    target_word = Column(String(100))
    native_word = Column(String(100))
    target_language = Column(String(10))
    phonetic = Column(String(100))
    audio_url = Column(String(500))
    example = Column(Text)
    status = Column(String(20), default="new")  # new/learning/learned
    correct_answers = Column(Integer, default=0)
    wrong_answers = Column(Integer, default=0)
    interval_days = Column(Integer, default=1)
    last_review_date = Column(Date)
    next_review_date = Column(Date)
    source = Column(String(50))
    added_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="vocabulary")


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    lesson_number = Column(Integer)
    date = Column(Date)
    topic = Column(String(200))
    duration_minutes = Column(Integer)
    grammar_score = Column(String(20))
    vocab_score = Column(String(20))
    writing_score = Column(String(20))
    ai_feedback = Column(Text)
    lesson_content_json = Column(Text)

    user = relationship("User", back_populates="lessons")


class ActivityLog(Base):
    __tablename__ = "activity_log"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    activity_date = Column(Date)
    activity_type = Column(String(50))  # lesson/vocab_trainer/dictionary
    minutes_spent = Column(Integer)

    user = relationship("User", back_populates="activity_log")


class EmailInvitation(Base):
    __tablename__ = "email_invitations"

    id = Column(Integer, primary_key=True)
    family_id = Column(Integer, ForeignKey("families.id"))
    email = Column(String(120), nullable=False)
    invite_token = Column(String(100), unique=True)
    status = Column(String(20), default="pending")  # pending/accepted/expired
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    accepted_by_user_id = Column(Integer, ForeignKey("users.id"))


class PasswordReset(Base):
    __tablename__ = "password_resets"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    temp_password_hash = Column(String(200), nullable=False)
    created_by_admin_id = Column(Integer, ForeignKey("users.id"))
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)


class DiagnosticResult(Base):
    """Результаты входного тестирования пользователя."""

    __tablename__ = "diagnostic_results"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    # Сырые ответы пользователя
    answers_json = Column(Text)  # JSON с ответами на все вопросы

    # Подсчитанные баллы
    grammar_score = Column(Integer, default=0)  # из 20
    vocabulary_score = Column(Integer, default=0)  # из 8
    reading_score = Column(Integer, default=0)  # из 3
    writing_score = Column(Integer, default=0)  # из 2
    total_score = Column(Integer, default=0)  # из 33

    # Анализ ИИ
    detected_level = Column(String(10))  # A0, A1, A2, B1, B2
    weak_spots_json = Column(Text)  # JSON: ["topic1", "topic2"]
    strong_spots_json = Column(Text)  # JSON: ["topic1", "topic2"]
    ai_feedback = Column(Text)  # Подробный разбор от ИИ

    # Цели пользователя (из анкеты)
    goals_json = Column(Text)  # JSON: ["travel", "work"]
    preferred_textbook = Column(String(50))  # enjoy_english_5, golitsynsky...
    study_mode = Column(String(20))  # school, self_study, classic_trainer
    minutes_per_day = Column(Integer, default=30)

    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", backref="diagnostic_result")


class TopicProgress(Base):
    """Прогресс пользователя по конкретной теме учебника."""

    __tablename__ = "topic_progress"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    textbook_id = Column(String(50))  # например: golitsynsky_beginner
    topic_id = Column(String(50))  # например: present_simple_basic
    status = Column(String(20), default="not_started")  # not_started, in_progress, completed
    score = Column(Integer, default=0)  # процент правильных ответов (0-100)
    completed_at = Column(DateTime)
    last_accessed = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", backref="topic_progress")

    __table_args__ = (UniqueConstraint("user_id", "textbook_id", "topic_id", name="uq_user_topic"),)
