"""General utility helpers used across the application.

Keep this module small and focused on pure, side-effect-free utility
functions (formatting, parsing, etc.).
"""

import uuid
from datetime import datetime, timezone


def now_utc() -> datetime:
    """Return the current UTC datetime (timezone-aware).

    Returns:
        Current UTC :class:`datetime` with ``tzinfo`` set.
    """
    return datetime.now(timezone.utc)


def is_valid_uuid(value: str) -> bool:
    """Check whether a string is a valid UUID4.

    Args:
        value: String to validate.

    Returns:
        ``True`` if the string can be parsed as a UUID, ``False`` otherwise.
    """
    try:
        uuid.UUID(value, version=4)
        return True
    except ValueError:
        return False
