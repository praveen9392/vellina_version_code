"""Database session factory and engine configuration.

All SQLAlchemy engine and session setup lives here. Other modules obtain
a ``Session`` by calling :func:`get_db` via FastAPI dependency injection.

Example::

    # In a FastAPI route:
    def my_route(db: Session = Depends(get_db)):
        ...
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,        # Re-validate connections before use (avoids stale conn errors)
    pool_size=10,              # Number of persistent connections in the pool
    max_overflow=20,           # Extra connections allowed beyond pool_size under load
    echo=settings.DEBUG,       # Log SQL statements in DEBUG mode only
)

# ---------------------------------------------------------------------------
# Session factory
# ---------------------------------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,   # Explicit transaction control
    autoflush=False,    # Prevent implicit flushes mid-transaction
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after use.

    This function is designed to be consumed via FastAPI's dependency
    injection system (``Depends(get_db)``).  It opens a new session for
    each request and closes it when the request finishes, even if an
    exception is raised.

    Yields:
        An active SQLAlchemy :class:`Session` bound to the configured engine.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
