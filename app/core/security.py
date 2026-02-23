"""Security utilities: password hashing and JWT token management.

This module is the single source of truth for all cryptographic operations.
It is intentionally kept free of database or HTTP concerns.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
BCRYPT_MAX_PASSWORD_LENGTH = 72  # bcrypt limitation


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt.

    Automatically truncates passwords longer than 72 characters to avoid
    bcrypt limitations.

    Args:
        plain_password: The raw password provided by the user.

    Returns:
        A bcrypt-hashed string safe to store in the database.
    """
    # Truncate password to 72 characters (bcrypt limitation)
    safe_password = plain_password[:BCRYPT_MAX_PASSWORD_LENGTH]
    return _pwd_context.hash(safe_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plaintext password against its stored bcrypt hash.

    Args:
        plain_password: The raw password to verify.
        hashed_password: The bcrypt hash retrieved from the database.

    Returns:
        True if the password matches, False otherwise.
    """
    # Truncate plaintext before verifying (to match hash limitations)
    safe_password = plain_password[:BCRYPT_MAX_PASSWORD_LENGTH]
    return _pwd_context.verify(safe_password, hashed_password)


# ---------------------------------------------------------------------------
# JWT tokens
# ---------------------------------------------------------------------------

def create_access_token(data: dict[str, Any]) -> str:
    """Create a signed JWT access token.

    The token includes an 'exp' claim computed from the current UTC time
    plus ACCESS_TOKEN_EXPIRE_MINUTES from settings.

    Args:
        data: Arbitrary claims to embed in the token payload.
              Must include "sub" (subject / user id) and "role".

    Returns:
        A signed JWT string ready to be sent to the client.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Decode and validate a JWT access token.

    Args:
        token: The raw JWT string received from the client.

    Returns:
        The decoded payload dict if the token is valid and not expired,
        or None if validation fails.
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None