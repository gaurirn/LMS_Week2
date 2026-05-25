"""Pydantic schemas (request / response DTOs)."""

from app.schemas.book_schema import (  # noqa: F401
    BookCreate,
    BookUpdate,
    BookResponse,
    BookListResponse,
)
from app.schemas.borrower_schema import (  # noqa: F401
    BorrowerCreate,
    BorrowerUpdate,
    BorrowerResponse,
    BorrowerListResponse,
)
from app.schemas.transaction_schema import (  # noqa: F401
    BorrowRequest,
    ReturnRequest,
    TransactionResponse,
    TransactionListResponse,
    DashboardStats,
)
from app.schemas.common_schema import APIResponse  # noqa: F401
