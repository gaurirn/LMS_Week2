"""
Domain-level validators

These complement Pydantic and are used at the service layer for rules
that depend on business context rather than field shape.
"""

import re
from typing import Optional


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_ISBN_RE = re.compile(r"^[0-9Xx\-]+$")


def is_valid_email(email: str) -> bool:
    """Cheap structural check used outside of Pydantic contexts."""
    return bool(_EMAIL_RE.match(email or ""))


def normalize_isbn(isbn: str) -> str:
    """Trim whitespace and uppercase the trailing 'X' if any."""
    return (isbn or "").strip().upper()


def is_valid_isbn_format(isbn: str) -> bool:
    """Allow digits, dashes, and a trailing X (10/13 ISBN)."""
    cleaned = normalize_isbn(isbn)
    if not _ISBN_RE.match(cleaned):
        return False
    digit_only = cleaned.replace("-", "")
    return len(digit_only) in (10, 13)


def normalize_keyword(keyword: Optional[str]) -> Optional[str]:
    if keyword is None:
        return None
    cleaned = keyword.strip()
    return cleaned or None
