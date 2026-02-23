"""SQLAlchemy ORM model for the ``companies`` table."""
import uuid

from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.db.base import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    # 🔥 FIXED: break circular FK using use_alter=True
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
            use_alter=True,                    # prevents circular DDL issue
            name="fk_companies_created_by",    # explicit constraint name (important)
        ),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    users = relationship("User", back_populates="company", foreign_keys="[User.company_id]")
