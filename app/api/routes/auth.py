"""Authentication routes: login and profile retrieval.

Endpoints:
    POST /auth/login  – Exchange credentials for a JWT token.
    GET  /auth/me     – Return the currently authenticated user's profile.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.schemas.user import UserResponse
from app.services import auth_service
from app.schemas.auth import LoginRequest

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="User login – obtain JWT access token",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate with email and password and receive a JWT.

    Uses OAuth2 password-grant form (``username`` field maps to email),
    making the endpoint compatible with the built-in OpenAPI "Authorize" button.

    Args:
        form_data: Standard OAuth2 form containing ``username`` (email) and
            ``password``.
        db: Injected database session.

    Returns:
        A :class:`~app.schemas.auth.TokenResponse` with the access token.

    Raises:
        HTTPException: 401 on invalid credentials.
        HTTPException: 403 if the account is deactivated.
    """
    login_data = LoginRequest(email=form_data.username, password=form_data.password)
    try:
        return auth_service.authenticate_user(db, login_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return profile data for the currently authenticated user.

    Args:
        current_user: Injected authenticated user from JWT.

    Returns:
        A :class:`~app.schemas.user.UserResponse` for the authenticated user.
    """
    return current_user  # type: ignore[return-value]
