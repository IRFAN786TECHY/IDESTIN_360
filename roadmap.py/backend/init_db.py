"""Bootstrap script to create the PostgreSQL database (if needed), tables, and column migrations."""
import os

try:
    import psycopg_binary._psycopg  # noqa: F401
except ImportError:
    os.environ.setdefault("PSYCOPG_IMPL", "python")

import psycopg
from dotenv import load_dotenv
from sqlalchemy.engine import make_url

load_dotenv()

from app.database import engine  # noqa: E402
from app import models  # noqa: F401, E402
from app.migrations import run_migrations  # noqa: E402


def ensure_database():
    db_url = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/pathwise")
    url = make_url(db_url)
    target_db = url.database or "pathwise"
    admin_url = url.set(database="postgres").render_as_string(hide_password=False).replace("+psycopg", "")

    with psycopg.connect(admin_url, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
            if not cur.fetchone():
                cur.execute(f'CREATE DATABASE "{target_db}"')
                print(f"Created PostgreSQL database '{target_db}'.")
            else:
                print(f"PostgreSQL database '{target_db}' already exists.")


if __name__ == "__main__":
    ensure_database()
    run_migrations(engine)
    print("All CAREERPATH 90 tables and migrations verified in PostgreSQL.")
