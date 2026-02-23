"""User service: CRUD operations and admin-specific user management.

All database mutations for users flow through this service to keep route
handlers thin and reusable.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import UserRole
# from app.core.security import hash_password  # Not using for now
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


def create_user(db: Session, data: UserCreate) -> User:
    """Create and persist a new user without hashing password for now."""

    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Email '{data.email}' is already registered.",
        )

    user = User(
        name=data.name,
        email=data.email,
        password_hash=data.password,  # <-- plaintext for now
        role=data.role,
        company_id=data.company_id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_id(db: Session, user_id: uuid.UUID) -> User:
    """Retrieve a user by their UUID primary key."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User '{user_id}' not found.",
        )
    return user


def list_users_by_role(db: Session, role: UserRole) -> list[User]:
    """Return all active users with the given role."""
    return db.query(User).filter(User.role == role, User.is_active == True).all()  # noqa: E712


def update_user(db: Session, user_id: uuid.UUID, data: UserUpdate) -> User:
    """Partially update a user record."""
    user = get_user_by_id(db, user_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def deactivate_user(db: Session, user_id: uuid.UUID) -> None:
    """Soft-delete a user by setting is_active to False."""
    user = get_user_by_id(db, user_id)
    user.is_active = False
    db.commit()