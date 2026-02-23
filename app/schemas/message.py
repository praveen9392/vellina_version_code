"""Pydantic schemas for ``Message`` request/response validation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """Payload to send a new message.

    Attributes:
        receiver_id: UUID of the intended recipient.
        content: Message body (1–5000 characters).
        project_id: Optional UUID to scope the message to a project thread.
    """

    receiver_id: uuid.UUID
    content: str = Field(..., min_length=1, max_length=5000)
    project_id: uuid.UUID | None = None


class MessageResponse(BaseModel):
    """Message data returned by API endpoints.

    Attributes:
        id: UUID primary key.
        sender_id: UUID of the sender.
        receiver_id: UUID of the receiver.
        project_id: UUID of the related project, if any.
        content: Message body.
        timestamp: UTC timestamp of when the message was sent.
    """

    id: uuid.UUID
    sender_id: uuid.UUID
    receiver_id: uuid.UUID
    project_id: uuid.UUID | None
    content: str
    timestamp: datetime

    model_config = {"from_attributes": True}
