"""
Transaction Schemas (borrow / return) + Dashboard stats DTO
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.book_schema import BookResponse
from app.schemas.borrower_schema import BorrowerResponse


# ---- Requests --------------------------------------------------------
class BorrowRequest(BaseModel):
    book_id: int = Field(..., ge=1)
    borrower_id: int = Field(..., ge=1)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"book_id": 1, "borrower_id": 1}
        }
    )


class ReturnRequest(BaseModel):
    transaction_id: int = Field(..., ge=1)

    model_config = ConfigDict(
        json_schema_extra={"example": {"transaction_id": 1}}
    )


# ---- Response --------------------------------------------------------
class TransactionResponse(BaseModel):
    transaction_id: int
    book_id: int
    borrower_id: int
    borrow_date: datetime
    return_date: Optional[datetime] = None

    # Embedded read models (omitted when None to keep payloads small)
    book: Optional[BookResponse] = None
    borrower: Optional[BorrowerResponse] = None

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[TransactionResponse]


# ---- Dashboard stats --------------------------------------------------
class DashboardStats(BaseModel):
    total_books: int
    available_books: int
    borrowed_books: int
    total_borrowers: int
    active_loans: int
    recent_transactions: List[TransactionResponse] = []
