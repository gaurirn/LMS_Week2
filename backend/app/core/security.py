"""
Security Primitives

Placeholder module for password hashing / JWT helpers used by future
authentication features. Implemented with the standard library so no
extra dependencies are pulled in until auth is enabled.

These helpers are NOT used by the current routes — they exist so the
architecture is ready for authentication without restructuring later.
"""

import hashlib
import hmac
import os
import secrets
from base64 import urlsafe_b64encode

from app.core.config import settings


# ---- Password hashing (PBKDF2-HMAC-SHA256) ---------------------------
def _pbkdf2(password: str, salt: bytes, iterations: int = 200_000) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )


def hash_password(password: str) -> str:
    """Return a base64-encoded `iter$salt$hash` string."""
    salt = os.urandom(16)
    iterations = 200_000
    digest = _pbkdf2(password, salt, iterations)
    return (
        f"{iterations}${urlsafe_b64encode(salt).decode()}"
        f"${urlsafe_b64encode(digest).decode()}"
    )


def verify_password(password: str, stored: str) -> bool:
    """Constant-time check against a value produced by `hash_password`."""
    try:
        iter_s, salt_b64, hash_b64 = stored.split("$")
        iterations = int(iter_s)
        salt = urlsafe_b64encode_to_bytes(salt_b64)
        expected = urlsafe_b64encode_to_bytes(hash_b64)
    except Exception:
        return False
    actual = _pbkdf2(password, salt, iterations)
    return hmac.compare_digest(expected, actual)


def urlsafe_b64encode_to_bytes(value: str) -> bytes:
    """Decode a urlsafe-b64 string (matching the encoder above)."""
    from base64 import urlsafe_b64decode

    padding = "=" * (-len(value) % 4)
    return urlsafe_b64decode(value + padding)


# ---- Tokens (placeholder) -------------------------------------------
def generate_token(num_bytes: int = 32) -> str:
    """Return a URL-safe random token (suitable for one-off use)."""
    return secrets.token_urlsafe(num_bytes)


__all__ = [
    "hash_password",
    "verify_password",
    "generate_token",
    "settings",  # re-exported for convenience
]
