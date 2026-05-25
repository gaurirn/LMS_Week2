"""Data-access layer."""

from app.crud.book_crud import BookCRUD, book_crud  # noqa: F401
from app.crud.borrower_crud import BorrowerCRUD, borrower_crud  # noqa: F401
from app.crud.transaction_crud import TransactionCRUD, transaction_crud  # noqa: F401
