"""
Shared / generic schemas.
"""

from typing import Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Uniform envelope used by every endpoint: { success, message, data }."""

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None
