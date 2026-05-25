"""
Borrower Schemas
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.constants import (
    BORROWER_NAME_MAX_LEN,
    BORROWER_NAME_MIN_LEN,
    PHONE_MAX_LEN,
    PHONE_MIN_LEN,
)


def _strip(value: Optional[str]) -> Optional[str]:
    return value.strip() if isinstance(value, str) else value


# ---- Base ------------------------------------------------------------
class BorrowerBase(BaseModel):
    borrower_name: str = Field(
        ...,
        min_length=BORROWER_NAME_MIN_LEN,
        max_length=BORROWER_NAME_MAX_LEN,
    )
    email: EmailStr
    phone: str = Field(..., min_length=PHONE_MIN_LEN, max_length=PHONE_MAX_LEN)

    @field_validator("borrower_name", "phone")
    @classmethod
    def _strip_strings(cls, value: str) -> str:
        return _strip(value)


# ---- Create ----------------------------------------------------------
class BorrowerCreate(BorrowerBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "borrower_name": "Jane Doe",
                "email": "jane@example.com",
                "phone": "+1-555-010-2030",
            }
        }
    )


# ---- Update ----------------------------------------------------------
class BorrowerUpdate(BaseModel):
    borrower_name: Optional[str] = Field(
        default=None,
        min_length=BORROWER_NAME_MIN_LEN,
        max_length=BORROWER_NAME_MAX_LEN,
    )
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(
        default=None, min_length=PHONE_MIN_LEN, max_length=PHONE_MAX_LEN
    )

    @field_validator("borrower_name", "phone")
    @classmethod
    def _strip_strings(cls, value: Optional[str]) -> Optional[str]:
        return _strip(value)

    def has_updates(self) -> bool:
        return any(v is not None for v in self.model_dump().values())


# ---- Response --------------------------------------------------------
class BorrowerResponse(BorrowerBase):
    borrower_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BorrowerListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[BorrowerResponse]
