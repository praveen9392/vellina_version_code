"""Company service: CRUD for company records."""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyUpdate


def create_company(
    db: Session, data: CompanyCreate, admin_id: uuid.UUID
) -> Company:
    """Create and persist a new company record.

    Args:
        db: Active database session.
        data: Validated company creation payload.
        admin_id: UUID of the admin user creating this company.

    Returns:
        The persisted :class:`~app.models.company.Company` instance.

    Raises:
        HTTPException: 409 if a company with the same name already exists.
    """
    existing = db.query(Company).filter(Company.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Company '{data.name}' already exists.",
        )
    company = Company(
        name=data.name,
        description=data.description,
        created_by=admin_id,
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def get_company(db: Session, company_id: uuid.UUID) -> Company:
    """Retrieve a company by UUID.

    Args:
        db: Active database session.
        company_id: UUID of the company.

    Returns:
        The matched :class:`~app.models.company.Company` instance.

    Raises:
        HTTPException: 404 if not found.
    """
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company '{company_id}' not found.",
        )
    return company


def list_companies(db: Session) -> list[Company]:
    """Return all companies.

    Args:
        db: Active database session.

    Returns:
        List of all :class:`~app.models.company.Company` instances.
    """
    return db.query(Company).all()


def update_company(
    db: Session, company_id: uuid.UUID, data: CompanyUpdate
) -> Company:
    """Partially update a company record.

    Args:
        db: Active database session.
        company_id: UUID of the company to update.
        data: Validated update payload.

    Returns:
        The updated :class:`~app.models.company.Company` instance.
    """
    company = get_company(db, company_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(company, field, value)
    db.commit()
    db.refresh(company)
    return company
