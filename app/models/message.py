"""SQLAlchemy ORM model for the ``messages`` table.

Messages support direct user-to-user communication and, optionally, discussion
threads scoped to a specific project.
"""

import uuid

from sqlalchemy import ForeignKey, Text,Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import  relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.db.base import Base


class Message(Base):
    """ORM representation of the ``messages`` table.

    Attributes:
        id: Auto-generated UUID primary key.
        sender_id: FK to the :class:`~app.models.user.User` who sent the
            message.
        receiver_id: FK to the :class:`~app.models.user.User` who should
            receive the message.
        project_id: Optional FK to a :class:`~app.models.project.Project`,
            allowing messages to be scoped to a project thread.
        content: The body of the message.
        timestamp: UTC timestamp set automatically when the row is inserted.
    """

    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    sender_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    receiver_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
    )

    content = Column(Text, nullable=False)

    timestamp = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    sender = relationship("User", back_populates="sent_messages", foreign_keys=[sender_id])
    receiver = relationship("User", back_populates="received_messages", foreign_keys=[receiver_id])
    project = relationship("Project", back_populates="messages")

    def __repr__(self):
        return f"<Message id={self.id} sender_id={self.sender_id} receiver_id={self.receiver_id}>"