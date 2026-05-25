"""
Book Schemas
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.constants import (
    AUTHOR_MAX_LEN,
    AUTHOR_MIN_LEN,
    CATEGORY_MAX_LEN,
    CATEGORY_MIN_LEN,
    ISBN_MAX_LEN,
    ISBN_MIN_LEN,
    TITLE_MAX_LEN,
    TITLE_MIN_LEN,
    AvailabilityStatus,
)


def _strip(value: Optional[str]) -> Optional[str]:
    return value.strip() if isinstance(value, str) else value


# ---- Base ------------------------------------------------------------
class BookBase(BaseModel):
    title: str = Field(..., min_length=TITLE_MIN_LEN, max_length=TITLE_MAX_LEN)
    author: str = Field(
        ..., min_length=AUTHOR_MIN_LEN, max_length=AUTHOR_MAX_LEN
    )
    category: str = Field(
        ..., min_length=CATEGORY_MIN_LEN, max_length=CATEGORY_MAX_LEN
    )
    isbn: str = Field(..., min_length=ISBN_MIN_LEN, max_length=ISBN_MAX_LEN)

    @field_validator("title", "author", "category", "isbn")
    @classmethod
    def _strip_strings(cls, value: str) -> str:
        return _strip(value)


# ---- Create ----------------------------------------------------------
class BookCreate(BookBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Clean Architecture",
                "author": "Robert C. Martin",
                "category": "Software Engineering",
                "isbn": "9780134494166",
            }
        }
    )


# ---- Update (partial) -----------------------------------------------
class BookUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None, min_length=TITLE_MIN_LEN, max_length=TITLE_MAX_LEN
    )
    author: Optional[str] = Field(
        default=None, min_length=AUTHOR_MIN_LEN, max_length=AUTHOR_MAX_LEN
    )
    category: Optional[str] = Field(
        default=None, min_length=CATEGORY_MIN_LEN, max_length=CATEGORY_MAX_LEN
    )
    isbn: Optional[str] = Field(
        default=None, min_length=ISBN_MIN_LEN, max_length=ISBN_MAX_LEN
    )
    availability_status: Optional[AvailabilityStatus] = None

    @field_validator("title", "author", "category", "isbn")
    @classmethod
    def _strip_strings(cls, value: Optional[str]) -> Optional[str]:
        return _strip(value)

    def has_updates(self) -> bool:
        return any(v is not None for v in self.model_dump().values())


# ---- Response --------------------------------------------------------
class BookResponse(BookBase):
    book_id: int
    availability_status: AvailabilityStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[BookResponse]
