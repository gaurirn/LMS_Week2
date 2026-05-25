"""
Transaction ORM Model

A transaction couples a `Book` and a `Borrower` over a borrow window.
`return_date` is NULL while the loan is active. ON DELETE is left
ambiguous (passive_deletes=True) so the service layer can enforce the
business rule "cannot delete a book that is currently borrowed".
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.book_model import Book
    from app.models.borrower_model import Borrower


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_transactions_book_open", "book_id", "return_date"),
        Index("ix_transactions_borrower_open", "borrower_id", "return_date"),
    )

    transaction_id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True
    )
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.book_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    borrower_id: Mapped[int] = mapped_column(
        ForeignKey("borrowers.borrower_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    borrow_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    return_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )

    book: Mapped["Book"] = relationship(back_populates="transactions")
    borrower: Mapped["Borrower"] = relationship(back_populates="transactions")

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<Transaction id={self.transaction_id} "
            f"book_id={self.book_id} borrower_id={self.borrower_id} "
            f"returned={self.return_date is not None}>"
        )

    @property
    def is_active(self) -> bool:
        """A loan is active while it has no return date."""
        return self.return_date is None
