import logging
import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import settings

logger = logging.getLogger("careerpath90.db")

try:
    import psycopg_binary._psycopg  # noqa: F401
except ImportError:
    os.environ.setdefault("PSYCOPG_IMPL", "python")

Base = declarative_base()

_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
_DEFAULT_PG_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/pathwise"
_LOCAL_SQLITE_URL = f"sqlite:///{(Path(__file__).resolve().parent.parent / 'careerpath90_local.db').as_posix()}"


def _make_engine(url: str):
    kwargs = {"pool_pre_ping": True, "future": True}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(url, **kwargs)


def _initialize_engine():
    configured_url = settings.DATABASE_URL
    candidate = _make_engine(configured_url)

    # In test mode (e.g. pytest/test_api.py sets SQLite), use directly
    if configured_url.startswith("sqlite"):
        return candidate, configured_url, True, ""

    try:
        with candidate.connect() as conn:
            conn.execute(text("SELECT 1"))
        return candidate, configured_url, True, ""
    except Exception as exc:
        err_msg = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
        # If .env wasn't created yet (using unconfigured default Postgres credentials) or local Postgres auth fails,
        # fall back gracefully to local SQLite dev DB so the backend starts cleanly for guests & local testing.
        if not _ENV_FILE.exists() or configured_url == _DEFAULT_PG_URL:
            logger.warning(
                "PostgreSQL connection failed (%s) and backend/.env is not configured. "
                "Falling back to local SQLite database at %s. Create backend/.env with a valid DATABASE_URL for PostgreSQL.",
                err_msg,
                _LOCAL_SQLITE_URL,
            )
            sqlite_engine = _make_engine(_LOCAL_SQLITE_URL)
            return sqlite_engine, _LOCAL_SQLITE_URL, True, f"SQLite fallback ({err_msg})"

        logger.error("PostgreSQL connection failed (%s). Database-backed endpoints will return 503.", err_msg)
        return candidate, configured_url, False, err_msg


engine, active_database_url, db_available, db_status_detail = _initialize_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
