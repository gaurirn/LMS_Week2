"""
Book CRUD

Only place that issues SQL for the Book entity. Keeps the service layer
swappable across databases or query strategies.
"""

from typing import List, Optional, Tuple

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.core.constants import AvailabilityStatus
from app.models.book_model import Book
from app.schemas.book_schema import BookCreate, BookUpdate


class BookCRUD:
    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    def create(self, db: Session, payload: BookCreate) -> Book:
        book = Book(
            title=payload.title,
            author=payload.author,
            category=payload.category,
            isbn=payload.isbn,
            availability_status=AvailabilityStatus.AVAILABLE.value,
        )
        db.add(book)
        db.commit()
        db.refresh(book)
        return book

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    def get_by_id(self, db: Session, book_id: int) -> Optional[Book]:
        return db.get(Book, book_id)

    def get_by_isbn(self, db: Session, isbn: str) -> Optional[Book]:
        stmt = select(Book).where(Book.isbn == isbn)
        return db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        availability: Optional[AvailabilityStatus] = None,
        order_by: str = "book_id",
        descending: bool = False,
    ) -> Tuple[List[Book], int]:
        stmt = select(Book)
        count_stmt = select(func.count(Book.book_id))

        if availability is not None:
            stmt = stmt.where(Book.availability_status == availability.value)
            count_stmt = count_stmt.where(
                Book.availability_status == availability.value
            )

        order_col = getattr(Book, order_by, Book.book_id)
        direction = desc if descending else asc
        stmt = (
            stmt.order_by(direction(order_col))
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )

        items = list(db.execute(stmt).scalars().all())
        total = int(db.execute(count_stmt).scalar_one())
        return items, total

    def search(
        self,
        db: Session,
        *,
        keyword: Optional[str] = None,
        title: Optional[str] = None,
        author: Optional[str] = None,
        category: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Book], int]:
        stmt = select(Book)
        count_stmt = select(func.count(Book.book_id))

        filters = []
        if keyword:
            pat = f"%{keyword.lower()}%"
            filters.append(
                or_(
                    func.lower(Book.title).like(pat),
                    func.lower(Book.author).like(pat),
                    func.lower(Book.category).like(pat),
                    func.lower(Book.isbn).like(pat),
                )
            )
        if title:
            filters.append(func.lower(Book.title).like(f"%{title.lower()}%"))
        if author:
            filters.append(func.lower(Book.author).like(f"%{author.lower()}%"))
        if category:
            filters.append(
                func.lower(Book.category).like(f"%{category.lower()}%")
            )

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        stmt = (
            stmt.order_by(asc(Book.title))
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )

        items = list(db.execute(stmt).scalars().all())
        total = int(db.execute(count_stmt).scalar_one())
        return items, total

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(
        self, db: Session, book: Book, payload: BookUpdate
    ) -> Book:
        data = payload.model_dump(exclude_unset=True, exclude_none=True)
        if "availability_status" in data and hasattr(
            data["availability_status"], "value"
        ):
            data["availability_status"] = data["availability_status"].value
        for field, value in data.items():
            setattr(book, field, value)
        db.add(book)
        db.commit()
        db.refresh(book)
        return book

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------
    def delete(self, db: Session, book: Book) -> None:
        db.delete(book)
        db.commit()

    # ------------------------------------------------------------------
    # Aggregates
    # ------------------------------------------------------------------
    def count(self, db: Session) -> int:
        return int(db.execute(select(func.count(Book.book_id))).scalar_one())

    def count_by_status(
        self, db: Session, status: AvailabilityStatus
    ) -> int:
        stmt = select(func.count(Book.book_id)).where(
            Book.availability_status == status.value
        )
        return int(db.execute(stmt).scalar_one())


book_crud = BookCRUD()
