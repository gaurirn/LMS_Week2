"""
Database Engine + Session

Creates the SQLAlchemy engine, declarative `Base`, and the
`SessionLocal` factory. Exposes `get_db()` as a FastAPI dependency
that yields a session and guarantees it is closed.

Switching from SQLite to PostgreSQL only requires changing
`DATABASE_URL` in `app/core/config.py`.
"""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


def _create_engine() -> Engine:
    connect_args = {}
    if settings.DATABASE_URL.startswith("sqlite"):
        # Required by SQLite when accessed from multiple threads.
        connect_args["check_same_thread"] = False

    return create_engine(
        settings.DATABASE_URL,
        echo=settings.SQL_ECHO,
        connect_args=connect_args,
        future=True,
    )


engine: Engine = _create_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Declarative base class shared by every ORM model."""


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a request-scoped DB session."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables. Called on application startup."""
    # Import models so Base.metadata is populated before create_all.
    from app.models import book_model, borrower_model, transaction_model  # noqa: F401
    from app.models import analytics_model  # noqa: F401

    Base.metadata.create_all(bind=engine)
