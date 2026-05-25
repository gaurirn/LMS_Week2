"""
Response Formatter

Tiny factories that produce uniformly-shaped `APIResponse` envelopes
from inside the service / router layers. Centralising this guarantees
every endpoint speaks the same JSON dialect.
"""

from typing import Any

from app.schemas.common_schema import APIResponse


def ok(data: Any = None, message: str = "OK") -> APIResponse:
    return APIResponse(success=True, message=message, data=data)


def created(data: Any = None, message: str = "Created") -> APIResponse:
    return APIResponse(success=True, message=message, data=data)


def fail(message: str, data: Any = None) -> APIResponse:
    return APIResponse(success=False, message=message, data=data)
