"""SQLAlchemy engine configuration for local and cloud database backends."""

import logging

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session

from app.config import settings
from app.db.models import Base

logger = logging.getLogger(__name__)


def create_database_engine(database_url: str) -> Engine:
    """Create an engine using URL-specific connection options.

    SQLite is retained for local development and tests. PostgreSQL URLs use
    SQLAlchemy's configured PostgreSQL driver and connection pooling defaults.
    Credentials are deliberately not written to logs.
    """
    engine_options = {"pool_pre_ping": True}
    if database_url.startswith("sqlite:"):
        engine_options["connect_args"] = {"check_same_thread": False}

    return create_engine(database_url, **engine_options)


engine = create_database_engine(settings.database_url)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_database():
    """Initialize database tables for the configured database."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized (dialect=%s)", engine.dialect.name)


def create_tables():
    """Create all tables; retained as a compatibility alias."""
    init_database()


def get_db() -> Session:
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """Create a database session for direct service use."""
    return SessionLocal()
