"""Message routes: general messaging accessible to all authenticated users.

Endpoints:
    POST /messages              – Send a message.
    GET  /messages/{user_id}    – Retrieve conversation with a specific user.
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse
from app.services import message_service

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.post(
    "",
    response_model=MessageResponse,
    summary="Send a message to any user",
)
def send_message(
    data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Send a direct message from the authenticated user to any recipient.

    Args:
        data: Validated message payload.
        current_user: Authenticated sender (any role).
        db: Injected database session.

    Returns:
        The persisted :class:`~app.schemas.message.MessageResponse`.
    """
    return message_service.send_message(db, data, current_user.id)  # type: ignore[return-value]


@router.get(
    "/{user_id}",
    response_model=list[MessageResponse],
    summary="Get conversation with a specific user",
)
def get_conversation(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    """Return the full message thread between the current user and another user.

    Args:
        user_id: UUID of the other participant in the conversation.
        current_user: Authenticated user requesting the conversation.
        db: Injected database session.

    Returns:
        Ordered list of :class:`~app.schemas.message.MessageResponse` items.
    """
    return message_service.get_conversation(db, current_user.id, user_id)  # type: ignore[return-value]
