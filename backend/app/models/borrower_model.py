"""
Borrower ORM Model

Represents a library member. Email is unique because it doubles as the
borrower's natural identifier in many real-world libraries.
"""

from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.transaction_model import Transaction


class Borrower(Base):
    __tablename__ = "borrowers"

    borrower_id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True
    )
    borrower_name: Mapped[str] = mapped_column(
        String(120), nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    phone: Mapped[str] = mapped_column(String(25), nullable=False)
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
        back_populates="borrower",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<Borrower id={self.borrower_id} name={self.borrower_name!r} "
            f"email={self.email!r}>"
        )
