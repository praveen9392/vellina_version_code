"""Message service: sending and retrieving direct messages."""

import uuid

from sqlalchemy.orm import Session

from app.models.message import Message
from app.schemas.message import MessageCreate


def send_message(db: Session, data: MessageCreate, sender_id: uuid.UUID) -> Message:
    """Persist a new message from a sender to a receiver.

    Args:
        db: Active database session.
        data: Validated message payload.
        sender_id: UUID of the authenticated user sending the message.

    Returns:
        The newly persisted :class:`~app.models.message.Message`.
    """
    message = Message(
        sender_id=sender_id,
        receiver_id=data.receiver_id,
        project_id=data.project_id,
        content=data.content,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_conversation(
    db: Session, user_a: uuid.UUID, user_b: uuid.UUID
) -> list[Message]:
    """Retrieve all messages exchanged between two users.

    Messages are returned in ascending chronological order.

    Args:
        db: Active database session.
        user_a: UUID of the first participant.
        user_b: UUID of the second participant.

    Returns:
        Ordered list of :class:`~app.models.message.Message` instances.
    """
    return (
        db.query(Message)
        .filter(
            (
                (Message.sender_id == user_a) & (Message.receiver_id == user_b)
            )
            | (
                (Message.sender_id == user_b) & (Message.receiver_id == user_a)
            )
        )
        .order_by(Message.timestamp.asc())
        .all()
    )


def list_messages_for_user(db: Session, user_id: uuid.UUID) -> list[Message]:
    """Return all messages sent to or received by a user.

    Args:
        db: Active database session.
        user_id: UUID of the user whose messages to retrieve.

    Returns:
        Ordered list of :class:`~app.models.message.Message` instances.
    """
    return (
        db.query(Message)
        .filter(
            (Message.sender_id == user_id) | (Message.receiver_id == user_id)
        )
        .order_by(Message.timestamp.asc())
        .all()
    )
