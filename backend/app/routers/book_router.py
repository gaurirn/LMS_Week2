"""
Book Router

Endpoints
---------
    GET    /books
    GET    /books/{id}
    POST   /books
    PUT    /books/{id}
    DELETE /books/{id}
"""

from typing import Optional

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.core.constants import AvailabilityStatus, Messages
from app.core.database import get_db
from app.schemas.book_schema import (
    BookCreate,
    BookListResponse,
    BookResponse,
    BookUpdate,
)
from app.schemas.common_schema import APIResponse
from app.services.book_service import BookService, book_service

router = APIRouter(prefix="/books", tags=["Books"])


def get_book_service() -> BookService:
    return book_service


@router.get(
    "",
    response_model=APIResponse[BookListResponse],
    summary="List books (paginated)",
)
def list_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    availability: Optional[AvailabilityStatus] = Query(default=None),
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    data = service.list_books(
        db, page=page, page_size=page_size, availability=availability
    )
    return APIResponse[BookListResponse](data=data)


@router.get(
    "/{book_id}",
    response_model=APIResponse[BookResponse],
    summary="Get a book by id",
)
def get_book(
    book_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    return APIResponse[BookResponse](data=service.get_book(db, book_id))


@router.post(
    "",
    response_model=APIResponse[BookResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a book",
)
def create_book(
    payload: BookCreate,
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    return APIResponse[BookResponse](
        message=Messages.BOOK_CREATED, data=service.create_book(db, payload)
    )


@router.put(
    "/{book_id}",
    response_model=APIResponse[BookResponse],
    summary="Update a book",
)
def update_book(
    payload: BookUpdate,
    book_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    return APIResponse[BookResponse](
        message=Messages.BOOK_UPDATED,
        data=service.update_book(db, book_id, payload),
    )


@router.delete(
    "/{book_id}",
    response_model=APIResponse[None],
    summary="Delete a book",
)
def delete_book(
    book_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BookService = Depends(get_book_service),
):
    service.delete_book(db, book_id)
    return APIResponse[None](message=Messages.BOOK_DELETED, data=None)
