"""
Borrower CRUD
"""

from typing import List, Optional, Tuple

from sqlalchemy import asc, func, or_, select
from sqlalchemy.orm import Session

from app.models.borrower_model import Borrower
from app.schemas.borrower_schema import BorrowerCreate, BorrowerUpdate


class BorrowerCRUD:
    def create(self, db: Session, payload: BorrowerCreate) -> Borrower:
        borrower = Borrower(
            borrower_name=payload.borrower_name,
            email=str(payload.email).lower(),
            phone=payload.phone,
        )
        db.add(borrower)
        db.commit()
        db.refresh(borrower)
        return borrower

    def get_by_id(self, db: Session, borrower_id: int) -> Optional[Borrower]:
        return db.get(Borrower, borrower_id)

    def get_by_email(self, db: Session, email: str) -> Optional[Borrower]:
        stmt = select(Borrower).where(Borrower.email == email.lower())
        return db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> Tuple[List[Borrower], int]:
        stmt = select(Borrower)
        count_stmt = select(func.count(Borrower.borrower_id))

        if keyword:
            pat = f"%{keyword.lower()}%"
            cond = or_(
                func.lower(Borrower.borrower_name).like(pat),
                func.lower(Borrower.email).like(pat),
                func.lower(Borrower.phone).like(pat),
            )
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        stmt = (
            stmt.order_by(asc(Borrower.borrower_name))
            .offset(max(0, (page - 1) * page_size))
            .limit(page_size)
        )

        items = list(db.execute(stmt).scalars().all())
        total = int(db.execute(count_stmt).scalar_one())
        return items, total

    def update(
        self, db: Session, borrower: Borrower, payload: BorrowerUpdate
    ) -> Borrower:
        data = payload.model_dump(exclude_unset=True, exclude_none=True)
        if "email" in data:
            data["email"] = str(data["email"]).lower()
        for field, value in data.items():
            setattr(borrower, field, value)
        db.add(borrower)
        db.commit()
        db.refresh(borrower)
        return borrower

    def delete(self, db: Session, borrower: Borrower) -> None:
        db.delete(borrower)
        db.commit()

    def count(self, db: Session) -> int:
        return int(
            db.execute(select(func.count(Borrower.borrower_id))).scalar_one()
        )


borrower_crud = BorrowerCRUD()
