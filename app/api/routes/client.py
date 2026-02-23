"""Client routes: service requests, project viewing, and messaging.

Clients can raise service requests, view their own projects, and send messages.

Endpoints:
    GET  /client/projects         – View own projects.
    POST /client/service-request  – Raise a new service request.
    GET  /client/service-requests – View own service requests.
    POST /client/messages         – Send a message.
    GET  /client/messages         – View own messages.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_client
from app.db.session import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse
from app.schemas.project import ProjectResponse
from app.schemas.service_request import ServiceRequestCreate, ServiceRequestResponse
from app.services import message_service, project_service, service_request_service

router = APIRouter(prefix="/client", tags=["Client"])


@router.get(
    "/projects",
    response_model=list[ProjectResponse],
    summary="View projects owned by this client",
)
def my_projects(
    current_user: User = Depends(require_client),
    db: Session = Depends(get_db),
) -> list[ProjectResponse]:
    """Return all projects belonging to the current client.

    Args:
        current_user: Authenticated client user.
        db: Injected database session.
    """
    return project_service.list_projects_for_client(db, current_user.id)  # type: ignore[return-value]


@router.post(
    "/service-request",
    response_model=ServiceRequestResponse,
    summary="Raise a new service request",
)
def raise_service_request(
    data: ServiceRequestCreate,
    current_user: User = Depends(require_client),
    db: Session = Depends(get_db),
) -> ServiceRequestResponse:
    """Submit a service request on behalf of the authenticated client.

    Args:
        data: Validated service request payload.
        current_user: Authenticated client (used as ``client_id``).
        db: Injected database session.
    """
    return service_request_service.create_service_request(  # type: ignore[return-value]
        db, data, current_user.id
    )


@router.get(
    "/service-requests",
    response_model=list[ServiceRequestResponse],
    summary="View own service requests",
)
def my_service_requests(
    current_user: User = Depends(require_client),
    db: Session = Depends(get_db),
) -> list[ServiceRequestResponse]:
    """Return all service requests raised by the current client.

    Args:
        current_user: Authenticated client user.
        db: Injected database session.
    """
    return service_request_service.list_service_requests_for_client(  # type: ignore[return-value]
        db, current_user.id
    )


@router.post(
    "/messages",
    response_model=MessageResponse,
    summary="Send a message",
)
def send_message(
    data: MessageCreate,
    current_user: User = Depends(require_client),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Send a direct message from this client.

    Args:
        data: Validated message payload.
        current_user: Authenticated client (set as sender).
        db: Injected database session.
    """
    return message_service.send_message(db, data, current_user.id)  # type: ignore[return-value]


@router.get(
    "/messages",
    response_model=list[MessageResponse],
    summary="Get all messages for this client",
)
def my_messages(
    current_user: User = Depends(require_client),
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    """Return all messages sent to or by the current client.

    Args:
        current_user: Authenticated client user.
        db: Injected database session.
    """
    return message_service.list_messages_for_user(db, current_user.id)  # type: ignore[return-value]
