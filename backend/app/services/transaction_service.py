"""
Transaction Service

Borrow / return workflows and dashboard aggregation. All cross-entity
business rules live here so the routers stay thin.

Borrow rules:
  - Book must exist.
  - Borrower must exist.
  - Book must be AVAILABLE.
  - Book is marked BORROWED.
  - A new transaction row is created with borrow_date=now and
    return_date=NULL.

Return rules:
  - Transaction must exist.
  - Transaction must not already be returned.
  - return_date is set to now.
  - The associated book is marked AVAILABLE.
"""

from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import AvailabilityStatus, Messages
from app.crud.book_crud import BookCRUD, book_crud
from app.crud.borrower_crud import BorrowerCRUD, borrower_crud
from app.crud.transaction_crud import TransactionCRUD, transaction_crud
from app.schemas.transaction_schema import (
    BorrowRequest,
    DashboardStats,
    ReturnRequest,
    TransactionListResponse,
    TransactionResponse,
)
from app.utils.helper import clamp_page_size


class TransactionService:
    def __init__(
        self,
        crud: TransactionCRUD = transaction_crud,
        book_repo: BookCRUD = book_crud,
        borrower_repo: BorrowerCRUD = borrower_crud,
    ) -> None:
        self._crud = crud
        self._books = book_repo
        self._borrowers = borrower_repo

    # ------------------------------------------------------------------
    # Borrow
    # ------------------------------------------------------------------
    def borrow_book(
        self, db: Session, payload: BorrowRequest
    ) -> TransactionResponse:
        book = self._books.get_by_id(db, payload.book_id)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.BOOK_NOT_FOUND.format(entity_id=payload.book_id),
            )
        if not book.is_available:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.BOOK_UNAVAILABLE.format(
                    entity_id=payload.book_id
                ),
            )
        borrower = self._borrowers.get_by_id(db, payload.borrower_id)
        if not borrower:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.BORROWER_NOT_FOUND.format(
                    entity_id=payload.borrower_id
                ),
            )

        # Flip the book and create the transaction atomically.
        book.mark_borrowed()
        db.add(book)
        txn = self._crud.create(
            db, book_id=book.book_id, borrower_id=borrower.borrower_id
        )
        # Refresh with eager-loaded relations for a complete response.
        txn = self._crud.get_by_id(db, txn.transaction_id, eager=True)
        return TransactionResponse.model_validate(txn)

    # ------------------------------------------------------------------
    # Return
    # ------------------------------------------------------------------
    def return_book(
        self, db: Session, payload: ReturnRequest
    ) -> TransactionResponse:
        txn = self._crud.get_by_id(db, payload.transaction_id, eager=True)
        if not txn:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.TRANSACTION_NOT_FOUND.format(
                    entity_id=payload.transaction_id
                ),
            )
        if not txn.is_active:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.TRANSACTION_ALREADY_RETURNED.format(
                    entity_id=payload.transaction_id
                ),
            )
        txn = self._crud.mark_returned(db, txn)
        # Flip the related book back to AVAILABLE.
        book = self._books.get_by_id(db, txn.book_id)
        if book:
            book.mark_available()
            db.add(book)
            db.commit()
            db.refresh(book)
        txn = self._crud.get_by_id(db, txn.transaction_id, eager=True)
        return TransactionResponse.model_validate(txn)

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    def list_transactions(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        active_only: Optional[bool] = None,
        book_id: Optional[int] = None,
        borrower_id: Optional[int] = None,
    ) -> TransactionListResponse:
        page = max(page, 1)
        page_size = clamp_page_size(page_size)
        items, total = self._crud.list(
            db,
            page=page,
            page_size=page_size,
            active_only=active_only,
            book_id=book_id,
            borrower_id=borrower_id,
        )
        return TransactionListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[TransactionResponse.model_validate(t) for t in items],
        )

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    def get_dashboard(self, db: Session, recent_limit: int = 5) -> DashboardStats:
        total_books = self._books.count(db)
        available = self._books.count_by_status(db, AvailabilityStatus.AVAILABLE)
        borrowed = self._books.count_by_status(db, AvailabilityStatus.BORROWED)
        total_borrowers = self._borrowers.count(db)
        active_loans = self._crud.count_active(db)
        recent = self._crud.recent(db, limit=recent_limit)
        return DashboardStats(
            total_books=total_books,
            available_books=available,
            borrowed_books=borrowed,
            total_borrowers=total_borrowers,
            active_loans=active_loans,
            recent_transactions=[
                TransactionResponse.model_validate(t) for t in recent
            ],
        )


transaction_service = TransactionService()
