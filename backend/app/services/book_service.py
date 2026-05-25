"""
Book Service

Enforces business rules around books:
  - Unique ISBN
  - Cannot delete a book that is currently borrowed
"""

from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import AvailabilityStatus, Messages
from app.crud.book_crud import BookCRUD, book_crud
from app.crud.transaction_crud import TransactionCRUD, transaction_crud
from app.schemas.book_schema import (
    BookCreate,
    BookListResponse,
    BookResponse,
    BookUpdate,
)
from app.utils.helper import clamp_page_size


class BookService:
    def __init__(
        self,
        crud: BookCRUD = book_crud,
        txn_crud: TransactionCRUD = transaction_crud,
    ) -> None:
        self._crud = crud
        self._txn_crud = txn_crud

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _get_or_404(self, db: Session, book_id: int):
        book = self._crud.get_by_id(db, book_id)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.BOOK_NOT_FOUND.format(entity_id=book_id),
            )
        return book

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    def create_book(self, db: Session, payload: BookCreate) -> BookResponse:
        existing = self._crud.get_by_isbn(db, payload.isbn)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.BOOK_ISBN_DUPLICATE.format(isbn=payload.isbn),
            )
        book = self._crud.create(db, payload)
        return BookResponse.model_validate(book)

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    def get_book(self, db: Session, book_id: int) -> BookResponse:
        return BookResponse.model_validate(self._get_or_404(db, book_id))

    def list_books(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        availability: Optional[AvailabilityStatus] = None,
    ) -> BookListResponse:
        page = max(page, 1)
        page_size = clamp_page_size(page_size)
        items, total = self._crud.list(
            db, page=page, page_size=page_size, availability=availability
        )
        return BookListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[BookResponse.model_validate(b) for b in items],
        )

    def search_books(
        self,
        db: Session,
        *,
        keyword: Optional[str] = None,
        title: Optional[str] = None,
        author: Optional[str] = None,
        category: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> BookListResponse:
        page = max(page, 1)
        page_size = clamp_page_size(page_size)
        items, total = self._crud.search(
            db,
            keyword=keyword,
            title=title,
            author=author,
            category=category,
            page=page,
            page_size=page_size,
        )
        return BookListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[BookResponse.model_validate(b) for b in items],
        )

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update_book(
        self, db: Session, book_id: int, payload: BookUpdate
    ) -> BookResponse:
        if not payload.has_updates():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided for an update.",
            )
        book = self._get_or_404(db, book_id)

        # ISBN uniqueness check when ISBN is being changed.
        if payload.isbn is not None and payload.isbn != book.isbn:
            existing = self._crud.get_by_isbn(db, payload.isbn)
            if existing is not None and existing.book_id != book.book_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=Messages.BOOK_ISBN_DUPLICATE.format(
                        isbn=payload.isbn
                    ),
                )
        updated = self._crud.update(db, book, payload)
        return BookResponse.model_validate(updated)

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------
    def delete_book(self, db: Session, book_id: int) -> None:
        book = self._get_or_404(db, book_id)
        if self._txn_crud.has_active_loan_for_book(db, book_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.BOOK_CANNOT_DELETE_BORROWED.format(
                    entity_id=book_id
                ),
            )
        self._crud.delete(db, book)


book_service = BookService()
