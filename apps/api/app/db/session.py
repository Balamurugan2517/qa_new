"""Database session configuration supporting Neon PostgreSQL and local SQLite."""
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError, ProgrammingError
from sqlalchemy.orm import scoped_session, sessionmaker

from app.core.config import settings

DATABASE_URL = settings.normalized_database_url
IS_SQLITE = DATABASE_URL.startswith("sqlite")

engine_kwargs = {
    "pool_pre_ping": True,
}
if IS_SQLITE:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # Neon serverless PostgreSQL friendly pool settings
    engine_kwargs["pool_recycle"] = 300
    engine_kwargs["pool_size"] = 5
    engine_kwargs["max_overflow"] = 10

engine = create_engine(DATABASE_URL, **engine_kwargs)

SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database - create tables safely across concurrent cold starts."""
    from app.models import Base

    try:
        Base.metadata.create_all(bind=engine, checkfirst=True)
    except (IntegrityError, ProgrammingError) as exc:
        error_msg = str(exc).lower()
        if "already exists" in error_msg or "duplicate key value" in error_msg:
            return
        raise