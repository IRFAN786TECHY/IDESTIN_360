"""Idempotent schema migrations for CAREERPATH 90 (PostgreSQL and SQLite)."""
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from .database import Base


def run_migrations(target_engine: Engine) -> None:
    """Create missing tables and safely add new columns to existing tables."""
    Base.metadata.create_all(bind=target_engine)

    inspector = inspect(target_engine)
    dialect = target_engine.dialect.name
    json_default = "'{}'::json" if dialect == "postgresql" else "'{}'"

    column_migrations = [
        ("users", "preferences", f"JSON NOT NULL DEFAULT {json_default}" if dialect == "postgresql" else "TEXT NOT NULL DEFAULT '{}'"),
        ("roadmaps", "client_roadmap_id", "VARCHAR(64)"),
        ("roadmaps", "degree", "VARCHAR(120)"),
        ("aptitude_attempts", "client_attempt_id", "VARCHAR(64)"),
        ("mock_interview_sessions", "client_session_id", "VARCHAR(64)"),
    ]

    with target_engine.begin() as conn:
        for table_name, col_name, col_ddl in column_migrations:
            if not inspector.has_table(table_name):
                continue
            existing_cols = {c["name"] for c in inspector.get_columns(table_name)}
            if col_name not in existing_cols:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_ddl}"))
