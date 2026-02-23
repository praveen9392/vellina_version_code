"""FastAPI dependency injection for authentication and role enforcement."""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.constants import UserRole
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User

# The OAuth2 scheme reads the Bearer token from the Authorization header.
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
from app.core.config import settings


def get_current_user(
    # token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Bypassed: Always return the seeded admin user."""
    user = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
    if user is None:
         # Fallback if seed didn't run for some reason
         raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin user not found. Please run seed script."
        )
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Bypassed: Always return the user."""
    return current_user


def require_employee(current_user: User = Depends(get_current_user)) -> User:
    """Bypassed: Always return the user."""
    return current_user


def require_client(current_user: User = Depends(get_current_user)) -> User:
    """Bypassed: Always return the user."""
    return current_user
