"""
Borrower Service

Enforces business rules around borrowers:
  - Unique email
  - Cannot delete a borrower with active loans
"""

from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import Messages
from app.crud.borrower_crud import BorrowerCRUD, borrower_crud
from app.crud.transaction_crud import TransactionCRUD, transaction_crud
from app.schemas.borrower_schema import (
    BorrowerCreate,
    BorrowerListResponse,
    BorrowerResponse,
    BorrowerUpdate,
)
from app.utils.helper import clamp_page_size


class BorrowerService:
    def __init__(
        self,
        crud: BorrowerCRUD = borrower_crud,
        txn_crud: TransactionCRUD = transaction_crud,
    ) -> None:
        self._crud = crud
        self._txn_crud = txn_crud

    def _get_or_404(self, db: Session, borrower_id: int):
        borrower = self._crud.get_by_id(db, borrower_id)
        if not borrower:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=Messages.BORROWER_NOT_FOUND.format(
                    entity_id=borrower_id
                ),
            )
        return borrower

    # ------------------------------------------------------------------
    def create_borrower(
        self, db: Session, payload: BorrowerCreate
    ) -> BorrowerResponse:
        existing = self._crud.get_by_email(db, str(payload.email))
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.BORROWER_EMAIL_DUPLICATE.format(
                    email=payload.email
                ),
            )
        borrower = self._crud.create(db, payload)
        return BorrowerResponse.model_validate(borrower)

    def get_borrower(self, db: Session, borrower_id: int) -> BorrowerResponse:
        return BorrowerResponse.model_validate(
            self._get_or_404(db, borrower_id)
        )

    def list_borrowers(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> BorrowerListResponse:
        page = max(page, 1)
        page_size = clamp_page_size(page_size)
        items, total = self._crud.list(
            db, page=page, page_size=page_size, keyword=keyword
        )
        return BorrowerListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[BorrowerResponse.model_validate(b) for b in items],
        )

    def update_borrower(
        self, db: Session, borrower_id: int, payload: BorrowerUpdate
    ) -> BorrowerResponse:
        if not payload.has_updates():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one field must be provided for an update.",
            )
        borrower = self._get_or_404(db, borrower_id)

        if payload.email is not None and str(payload.email).lower() != borrower.email:
            existing = self._crud.get_by_email(db, str(payload.email))
            if existing is not None and existing.borrower_id != borrower.borrower_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=Messages.BORROWER_EMAIL_DUPLICATE.format(
                        email=payload.email
                    ),
                )
        updated = self._crud.update(db, borrower, payload)
        return BorrowerResponse.model_validate(updated)

    def delete_borrower(self, db: Session, borrower_id: int) -> None:
        borrower = self._get_or_404(db, borrower_id)
        if self._txn_crud.has_active_loan_for_borrower(db, borrower_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=Messages.BORROWER_HAS_ACTIVE_LOANS.format(
                    entity_id=borrower_id
                ),
            )
        self._crud.delete(db, borrower)


borrower_service = BorrowerService()
