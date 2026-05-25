"""
Book ORM Model

Each row represents a physical book (or copy) in the library. The
`availability_status` column drives the borrow/return workflow: a book
can only be borrowed while `AVAILABLE`.
"""

from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import AvailabilityStatus
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.transaction_model import Transaction


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        Index("ix_books_title_author", "title", "author"),
    )

    book_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    author: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    isbn: Mapped[str] = mapped_column(
        String(20), nullable=False, unique=True, index=True
    )
    availability_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=AvailabilityStatus.AVAILABLE.value,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    transactions: Mapped[List["Transaction"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<Book id={self.book_id} title={self.title!r} "
            f"status={self.availability_status}>"
        )

    # ---- Convenience properties --------------------------------------
    @property
    def is_available(self) -> bool:
        return self.availability_status == AvailabilityStatus.AVAILABLE.value

    def mark_borrowed(self) -> None:
        self.availability_status = AvailabilityStatus.BORROWED.value

    def mark_available(self) -> None:
        self.availability_status = AvailabilityStatus.AVAILABLE.value
