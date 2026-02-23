"""Authentication service: login and token generation.

Business logic for authenticating users lives here, completely separated
from the route layer. Routes only call into this service.
"""

from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse


def authenticate_user(db: Session, login_data: LoginRequest) -> TokenResponse:
    """Authenticate a user and return a JWT access token.

    Args:
        db: Active database session.
        login_data: Credentials submitted by the user.

    Returns:
        A :class:`~app.schemas.auth.TokenResponse` containing the JWT and
        metadata.

    Raises:
        ValueError: If the email is not found or the password is incorrect.
        PermissionError: If the user account is deactivated.
    """
    user: User | None = (
        db.query(User).filter(User.email == login_data.email).first()
    )

    if not user or not verify_password(login_data.password, user.password_hash):
        raise ValueError("Invalid email or password.")

    if not user.is_active:
        raise PermissionError("Account is deactivated. Contact an administrator.")

    token = create_access_token({"sub": str(user.id), "role": user.role.value})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=str(user.id),
        role=user.role.value,
        name=user.name,
    )
