"""Service request service: creation, approval, and rejection.

Core business rule:
    When an admin **approves** a service request the service layer
    automatically creates a corresponding :class:`~app.models.project.Project`
    and links it to the requesting client and requested service.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import ServiceRequestStatus
from app.models.service_request import ServiceRequest
from app.schemas.service_request import ServiceRequestCreate
from app.services import project_service
from app.schemas.project import ProjectCreate


def create_service_request(
    db: Session, data: ServiceRequestCreate, client_id: uuid.UUID
) -> ServiceRequest:
    """Create a new service request on behalf of a client.

    Args:
        db: Active database session.
        data: Validated request payload (service_id, description).
        client_id: UUID of the authenticated client user.

    Returns:
        The persisted :class:`~app.models.service_request.ServiceRequest`.
    """
    service_request = ServiceRequest(
        client_id=client_id,
        service_id=data.service_id,
        description=data.description,
        status=ServiceRequestStatus.PENDING,
    )
    db.add(service_request)
    db.commit()
    db.refresh(service_request)
    return service_request


def get_service_request(db: Session, request_id: uuid.UUID) -> ServiceRequest:
    """Retrieve a service request by its UUID.

    Args:
        db: Active database session.
        request_id: UUID of the service request.

    Returns:
        The matched :class:`~app.models.service_request.ServiceRequest`.

    Raises:
        HTTPException: 404 if not found.
    """
    req = db.query(ServiceRequest).filter(ServiceRequest.id == request_id).first()
    if not req:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service request '{request_id}' not found.",
        )
    return req


def approve_service_request(db: Session, request_id: uuid.UUID) -> ServiceRequest:
    """Approve a pending service request and auto-create the project.

    When approved:
    1. The service request ``status`` is set to ``approved``.
    2. A new :class:`~app.models.project.Project` is automatically created,
       linking the client, service, and generating a default name.

    Args:
        db: Active database session.
        request_id: UUID of the service request to approve.

    Returns:
        The updated :class:`~app.models.service_request.ServiceRequest`.

    Raises:
        HTTPException: 404 if not found.
        HTTPException: 400 if the request is not in ``pending`` state.
    """
    req = get_service_request(db, request_id)

    if req.status != ServiceRequestStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot approve a request with status '{req.status.value}'.",
        )

    req.status = ServiceRequestStatus.APPROVED

    # Auto-create a project for the approved request
    project_data = ProjectCreate(
        name=f"Project for Service Request {str(req.id)[:8]}",
        description=req.description,
        client_id=req.client_id,
        service_id=req.service_id,
    )
    project_service.create_project(db, project_data)

    db.commit()
    db.refresh(req)
    return req


def reject_service_request(db: Session, request_id: uuid.UUID) -> ServiceRequest:
    """Reject a pending service request.

    Args:
        db: Active database session.
        request_id: UUID of the service request to reject.

    Returns:
        The updated :class:`~app.models.service_request.ServiceRequest`.

    Raises:
        HTTPException: 404 if not found.
        HTTPException: 400 if the request is not in ``pending`` state.
    """
    req = get_service_request(db, request_id)

    if req.status != ServiceRequestStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot reject a request with status '{req.status.value}'.",
        )

    req.status = ServiceRequestStatus.REJECTED
    db.commit()
    db.refresh(req)
    return req


def list_all_service_requests(db: Session) -> list[ServiceRequest]:
    """Return all service requests (admin view).

    Args:
        db: Active database session.

    Returns:
        A list of all :class:`~app.models.service_request.ServiceRequest` rows.
    """
    return db.query(ServiceRequest).all()


def list_service_requests_for_client(
    db: Session, client_id: uuid.UUID
) -> list[ServiceRequest]:
    """Return all service requests raised by a specific client.

    Args:
        db: Active database session.
        client_id: UUID of the client user.

    Returns:
        Filtered list of :class:`~app.models.service_request.ServiceRequest`.
    """
    return (
        db.query(ServiceRequest)
        .filter(ServiceRequest.client_id == client_id)
        .all()
    )
