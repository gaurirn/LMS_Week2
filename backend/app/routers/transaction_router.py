"""
Transaction, Dashboard and Search Routers

Three routers in one module so transaction-related URLs (borrow,
return, transactions, dashboard, search) stay grouped.

Endpoints
---------
    POST /borrow
    POST /return
    GET  /transactions
    GET  /dashboard/stats
    GET  /search
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.constants import AvailabilityStatus, Messages
from app.core.database import get_db
from app.schemas.book_schema import BookListResponse
from app.schemas.common_schema import APIResponse
from app.schemas.transaction_schema import (
    BorrowRequest,
    DashboardStats,
    ReturnRequest,
    TransactionListResponse,
    TransactionResponse,
)
from app.services.book_service import BookService, book_service
from app.services.transaction_service import (
    TransactionService,
    transaction_service,
)


def get_transaction_service() -> TransactionService:
    return transaction_service


def get_book_service() -> BookService:
    return book_service


# ---- Transaction router ----------------------------------------------
router = APIRouter(tags=["Transactions"])


@router.post(
    "/borrow",
    response_model=APIResponse[TransactionResponse],
    summary="Borrow a book",
)
def borrow_book(
    payload: BorrowRequest,
    db: Session = Depends(get_db),
    service: TransactionService = Depends(get_transaction_service),
):
    return APIResponse[TransactionResponse](
        message=Messages.TRANSACTION_BORROW_OK,
        data=service.borrow_book(db, payload),
    )


@router.post(
    "/return",
    response_model=APIResponse[TransactionResponse],
    summary="Return a borrowed book",
)
def return_book(
    payload: ReturnRequest,
    db: Session = Depends(get_db),
    service: TransactionService = Depends(get_transaction_service),
):
    return APIResponse[TransactionResponse](
        message=Messages.TRANSACTION_RETURN_OK,
        data=service.return_book(db, payload),
    )


@router.get(
    "/transactions",
    response_model=APIResponse[TransactionListResponse],
    summary="List borrow/return transactions",
)
def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    active_only: Optional[bool] = Query(default=None),
    book_id: Optional[int] = Query(default=None, ge=1),
    borrower_id: Optional[int] = Query(default=None, ge=1),
    db: Session = Depends(get_db),
    service: TransactionService = Depends(get_transaction_service),
):
    data = service.list_transactions(
        db,
        page=page,
        page_size=page_size,
        active_only=active_only,
        book_id=book_id,
        borrower_id=borrower_id,
    )
    return APIResponse[TransactionListResponse](data=data)


# ---- Dashboard router -------------------------------------------------
dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@dashboard_router.get(
    "/stats",
    response_model=APIResponse[DashboardStats],
    summary="Dashboard aggregates",
)
def dashboard_stats(
    recent_limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    service: TransactionService = Depends(get_transaction_service),
):
    return APIResponse[DashboardStats](
        data=service.get_dashboard(db, recent_limit=recent_limit)
    )


# ---- Search router ----------------------------------------------------
search_router = APIRouter(prefix="/search", tags=["Search"])


@search_router.get(
    "",
    response_model=APIResponse[BookListResponse],
    summary="Search books by keyword / title / author / category",
)
def search_books(
    keyword: Optional[str] = Query(default=None),
    title: Optional[str] = Query(default=None),
    author: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    availability: Optional[AvailabilityStatus] = Query(default=None),  # noqa: ARG001
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    data = service.search_books(
        db,
        keyword=keyword,
        title=title,
        author=author,
        category=category,
        page=page,
        page_size=page_size,
    )
    return APIResponse[BookListResponse](data=data)
