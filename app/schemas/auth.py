"""Pydantic schemas for authentication (login / token).

Kept separate from ``user.py`` schemas to avoid circular imports and keep
auth-specific validation isolated.
"""

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    """Credentials submitted on the login endpoint.

    Attributes:
        email: Registered email address.
        password: Plaintext password to verify.
    """

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token payload returned after successful login.

    Attributes:
        access_token: Signed JWT string.
        token_type: Always ``"bearer"``.
        user_id: String representation of the authenticated user's UUID.
        role: Role of the authenticated user.
        name: Display name of the authenticated user.
    """

    access_token: str
    token_type: str = "bearer"
    user_id: str
    role: str
    name: str
