from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    preferences = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    roadmaps = relationship("Roadmap", back_populates="user", cascade="all, delete-orphan")


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    client_roadmap_id = Column(String(64), nullable=True, index=True)
    domain = Column(String(100), nullable=False)
    duration_days = Column(Integer, nullable=False, default=90)
    skill_level = Column(String(40), nullable=False)
    daily_hours = Column(String(40), nullable=False)
    degree = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="roadmaps")
    days = relationship(
        "RoadmapDay",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        order_by="RoadmapDay.day_number",
    )


class RoadmapDay(Base):
    __tablename__ = "roadmap_days"
    __table_args__ = (UniqueConstraint("roadmap_id", "day_number", name="uq_roadmap_day"),)

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    day_number = Column(Integer, nullable=False)
    phase_number = Column(Integer, nullable=False)
    phase_name = Column(String(80), nullable=False)
    topic = Column(String(255), nullable=False)
    estimated_hours = Column(String(40), nullable=False)
    objectives = Column(JSON, nullable=False, default=list)
    coding_exercises = Column(JSON, nullable=False, default=list)
    interview_questions = Column(JSON, nullable=False, default=list)
    mini_assignment = Column(Text, nullable=False)
    resources = Column(JSON, nullable=False, default=list)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    user_notes = Column(Text, default="", nullable=False)

    roadmap = relationship("Roadmap", back_populates="days")


class CodingAttempt(Base):
    __tablename__ = "coding_attempts"
    __table_args__ = (UniqueConstraint("user_id", "challenge_id", name="uq_user_challenge"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    challenge_id = Column(String(120), nullable=False)
    domain = Column(String(100), nullable=False)
    code = Column(Text, default="", nullable=False)
    solved = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class TechQuestionProgress(Base):
    __tablename__ = "tech_question_progress"
    __table_args__ = (UniqueConstraint("user_id", "question_id", name="uq_user_tech_q"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(String(120), nullable=False)
    practiced = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class HrAnswer(Base):
    __tablename__ = "hr_answers"
    __table_args__ = (UniqueConstraint("user_id", "question_id", name="uq_user_hr_q"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(String(120), nullable=False)
    answer = Column(Text, default="", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class AptitudeAttempt(Base):
    __tablename__ = "aptitude_attempts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    client_attempt_id = Column(String(64), nullable=True, index=True)
    category = Column(String(60), nullable=False)
    score = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ProjectProgress(Base):
    __tablename__ = "project_progress"
    __table_args__ = (UniqueConstraint("user_id", "project_id", name="uq_user_project"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(String(120), nullable=False)
    status = Column(String(40), default="Not Started", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class ResumeItemProgress(Base):
    __tablename__ = "resume_item_progress"
    __table_args__ = (UniqueConstraint("user_id", "item_id", name="uq_user_resume_item"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(String(120), nullable=False)
    checked = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class ResumeBulletStore(Base):
    __tablename__ = "resume_bullet_stores"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    bullets = Column(JSON, default=list, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class MockInterviewSession(Base):
    __tablename__ = "mock_interview_sessions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    client_session_id = Column(String(64), nullable=True, index=True)
    domain = Column(String(100), nullable=False)
    round_type = Column(String(60), nullable=False)
    score = Column(Integer, nullable=False)
    notes = Column(Text, default="", nullable=False)
    duration_minutes = Column(Integer, default=10, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class LearningHistoryEvent(Base):
    __tablename__ = "learning_history"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    client_event_id = Column(String(64), nullable=True, index=True)
    event_type = Column(String(60), nullable=False)
    title = Column(String(255), nullable=False)
    domain = Column(String(100), default="", nullable=False)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
