import logging

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.constants import UserRole
# from app.core.security import hash_password  # Not using for now
import app.db.all_models  # noqa: F401 – registers all models with Base.metadata
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User

logger = logging.getLogger(__name__)


def create_tables() -> None:
    """Create all database tables derived from Base.metadata."""
    logger.info("Creating database tables …")
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created successfully.")


def seed_admin(db: Session) -> None:
    """Insert the root admin user if it does not already exist."""
    existing = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
    if existing:
        logger.info("Admin user already exists – skipping seed.")
        return

    admin = User(
        name=settings.ADMIN_NAME,
        email=settings.ADMIN_EMAIL,
        password_hash=settings.ADMIN_PASSWORD,  # <-- plaintext for now
        role=UserRole.ADMIN,
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    logger.info("Admin user created: %s", settings.ADMIN_EMAIL)


def init_db() -> None:
    """Orchestrate table creation and admin seeding."""
    create_tables()
    db: Session = SessionLocal()
    try:
        seed_admin(db)
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()