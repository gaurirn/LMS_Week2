"""
Application Constants

Centralised enums, length limits and human-readable messages.
"""

from enum import Enum


class AvailabilityStatus(str, Enum):
    """Lifecycle states for a book copy."""

    AVAILABLE = "available"
    BORROWED = "borrowed"


# ---- Field length limits --------------------------------------------
TITLE_MIN_LEN = 1
TITLE_MAX_LEN = 200
AUTHOR_MIN_LEN = 1
AUTHOR_MAX_LEN = 150
CATEGORY_MIN_LEN = 1
CATEGORY_MAX_LEN = 100
ISBN_MIN_LEN = 10
ISBN_MAX_LEN = 20
BORROWER_NAME_MIN_LEN = 2
BORROWER_NAME_MAX_LEN = 120
PHONE_MIN_LEN = 7
PHONE_MAX_LEN = 25


# ---- API response messages -----------------------------------------
class Messages:
    BOOK_CREATED = "Book created successfully."
    BOOK_UPDATED = "Book updated successfully."
    BOOK_DELETED = "Book deleted successfully."
    BOOK_NOT_FOUND = "Book with id={entity_id} was not found."
    BOOK_ISBN_DUPLICATE = "A book with ISBN '{isbn}' already exists."
    BOOK_CANNOT_DELETE_BORROWED = (
        "Book id={entity_id} is currently borrowed and cannot be deleted."
    )
    BOOK_UNAVAILABLE = "Book id={entity_id} is not available for borrowing."

    BORROWER_CREATED = "Borrower created successfully."
    BORROWER_UPDATED = "Borrower updated successfully."
    BORROWER_DELETED = "Borrower deleted successfully."
    BORROWER_NOT_FOUND = "Borrower with id={entity_id} was not found."
    BORROWER_EMAIL_DUPLICATE = (
        "A borrower with email '{email}' already exists."
    )
    BORROWER_HAS_ACTIVE_LOANS = (
        "Borrower id={entity_id} has active loans and cannot be deleted."
    )

    TRANSACTION_BORROW_OK = "Book borrowed successfully."
    TRANSACTION_RETURN_OK = "Book returned successfully."
    TRANSACTION_NOT_FOUND = (
        "Transaction with id={entity_id} was not found."
    )
    TRANSACTION_ALREADY_RETURNED = (
        "Transaction id={entity_id} has already been returned."
    )

    VALIDATION_ERROR = "One or more fields failed validation."
    DATABASE_ERROR = "An unexpected database error occurred."
    INTERNAL_ERROR = "An unexpected error occurred. Please try again later."
