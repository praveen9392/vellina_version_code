"""Service (offering) service: CRUD for company service offerings."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.service import Service
from app.schemas.service import ServiceCreate, ServiceUpdate


def create_service(
    db: Session, data: ServiceCreate, admin_id: uuid.UUID
) -> Service:
    """Create a new service offering.

    Args:
        db: Active database session.
        data: Validated service creation payload.
        admin_id: UUID of the admin who is creating the service.

    Returns:
        The persisted :class:`~app.models.service.Service` instance.

    Raises:
        HTTPException: 409 if a service with the same name already exists.
    """
    existing = db.query(Service).filter(Service.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Service '{data.name}' already exists.",
        )
    service = Service(
        name=data.name,
        description=data.description,
        created_by=admin_id,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


def get_service(db: Session, service_id: uuid.UUID) -> Service:
    """Retrieve a service by UUID.

    Args:
        db: Active database session.
        service_id: UUID of the service to retrieve.

    Returns:
        The matched :class:`~app.models.service.Service` instance.

    Raises:
        HTTPException: 404 if not found.
    """
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service '{service_id}' not found.",
        )
    return service


def list_services(db: Session) -> list[Service]:
    """Return all available services.

    Args:
        db: Active database session.

    Returns:
        List of all :class:`~app.models.service.Service` instances.
    """
    return db.query(Service).all()


def update_service(
    db: Session, service_id: uuid.UUID, data: ServiceUpdate
) -> Service:
    """Partially update a service record.

    Args:
        db: Active database session.
        service_id: UUID of the service to update.
        data: Validated update payload.

    Returns:
        The updated :class:`~app.models.service.Service` instance.
    """
    service = get_service(db, service_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service
