"""
Transaction CRUD
"""

from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.models.transaction_model import Transaction


class TransactionCRUD:
    # ------------------------------------------------------------------
    # Create / update
    # ------------------------------------------------------------------
    def create(
        self, db: Session, *, book_id: int, borrower_id: int
    ) -> Transaction:
        txn = Transaction(
            book_id=book_id,
            borrower_id=borrower_id,
            borrow_date=datetime.utcnow(),
            return_date=None,
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)
        return txn

    def mark_returned(
        self, db: Session, txn: Transaction, *, when: Optional[datetime] = None
    ) -> Transaction:
        txn.return_date = when or datetime.utcnow()
        db.add(txn)
        db.commit()
        db.refresh(txn)
        return txn

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------
    def get_by_id(
        self, db: Session, transaction_id: int, *, eager: bool = False
    ) -> Optional[Transaction]:
        stmt = select(Transaction).where(
            Transaction.transaction_id == transaction_id
        )
        if eager:
            stmt = stmt.options(
                joinedload(Transaction.book),
                joinedload(Transaction.borrower),
            )
        return db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        active_only: Optional[bool] = None,
        book_id: Optional[int] = None,
        borrower_id: Optional[int] = None,
    ) -> Tuple[List[Transaction], int]:
        stmt = select(Transaction).options(
            joinedload(Transaction.book),
            joinedload(Transaction.borrower),
        )
        count_stmt = select(func.count(Transaction.transaction_id))

        if active_only is True:
            stmt = stmt.where(Transaction.return_date.is_(None))
            count_stmt = count_stmt.where(Transaction.return_date.is_(None))
        elif active_only is False:
            stmt = stmt.where(Transaction.return_date.is_not(None))
            count_stmt = count_stmt.where(
                Transaction.return_date.is_not(None)
            )

        if book_id is not None:
            stmt = stmt.where(Transaction.book_id == book_id)
            count_stmt = count_stmt.where(Transaction.book_id == book_id)

        if borrower_id is not None:
            stmt = stmt.where(Transaction.borrower_id == borrower_id)
            count_stmt = count_stmt.where(
                Transaction.borrower_id == borrower_id
            )

        stmt = (
            stmt.order_by(desc(Transaction.borrow_date))
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )

        items = list(db.execute(stmt).unique().scalars().all())
        total = int(db.execute(count_stmt).scalar_one())
        return items, total

    # ------------------------------------------------------------------
    # Aggregates
    # ------------------------------------------------------------------
    def count_active(self, db: Session) -> int:
        stmt = select(func.count(Transaction.transaction_id)).where(
            Transaction.return_date.is_(None)
        )
        return int(db.execute(stmt).scalar_one())

    def has_active_loan_for_book(self, db: Session, book_id: int) -> bool:
        stmt = (
            select(Transaction.transaction_id)
            .where(Transaction.book_id == book_id)
            .where(Transaction.return_date.is_(None))
            .limit(1)
        )
        return db.execute(stmt).scalar_one_or_none() is not None

    def has_active_loan_for_borrower(
        self, db: Session, borrower_id: int
    ) -> bool:
        stmt = (
            select(Transaction.transaction_id)
            .where(Transaction.borrower_id == borrower_id)
            .where(Transaction.return_date.is_(None))
            .limit(1)
        )
        return db.execute(stmt).scalar_one_or_none() is not None

    def recent(
        self, db: Session, limit: int = 5
    ) -> List[Transaction]:
        stmt = (
            select(Transaction)
            .options(
                joinedload(Transaction.book),
                joinedload(Transaction.borrower),
            )
            .order_by(desc(Transaction.borrow_date))
            .limit(limit)
        )
        return list(db.execute(stmt).unique().scalars().all())


transaction_crud = TransactionCRUD()
