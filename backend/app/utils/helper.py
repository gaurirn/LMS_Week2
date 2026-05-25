"""
General Helpers
"""

from datetime import datetime
from typing import Any, Dict

from app.core.config import settings


def clamp_page_size(value: int) -> int:
    if value < 1:
        return settings.DEFAULT_PAGE_SIZE
    return min(value, settings.MAX_PAGE_SIZE)


def to_iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat() + "Z"


def envelope(
    *,
    success: bool = True,
    message: str = "OK",
    data: Any = None,
) -> Dict[str, Any]:
    return {"success": success, "message": message, "data": data}
