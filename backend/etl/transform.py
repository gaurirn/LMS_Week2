"""
ETL Transform Stage
Cleans and validates DataFrames using Pandas before loading into the database.

Transformations applied:
  Books     – strip whitespace, drop nulls on required fields, deduplicate by isbn.
  Borrowers – strip/lowercase email, drop nulls on required fields, deduplicate by email.
  Transactions – parse dates, drop rows with invalid references or missing required fields,
                 deduplicate exact duplicates.
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def transform_books(df: pd.DataFrame) -> pd.DataFrame:
    original_count = len(df)

    # Strip whitespace from string columns
    str_cols = ["title", "author", "category", "isbn", "availability_status"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Drop rows missing required fields
    df = df.dropna(subset=["title", "author", "category", "isbn"])
    df = df[df["title"].str.len() > 0]
    df = df[df["isbn"].str.len() >= 10]

    # Normalise availability_status
    valid_statuses = {"available", "borrowed"}
    df["availability_status"] = df["availability_status"].str.lower()
    df.loc[~df["availability_status"].isin(valid_statuses), "availability_status"] = "available"

    # Deduplicate by isbn (keep first occurrence)
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["isbn"], keep="first")
    dupes = before_dedup - len(df)
    if dupes:
        logger.warning("Dropped %d duplicate book ISBNs during transform", dupes)

    dropped = original_count - len(df)
    logger.info(
        "Books transform: %d in → %d out (%d dropped)", original_count, len(df), dropped
    )
    return df.reset_index(drop=True)


def transform_borrowers(df: pd.DataFrame) -> pd.DataFrame:
    original_count = len(df)

    # Strip whitespace; normalise email to lowercase
    df["borrower_name"] = df["borrower_name"].astype(str).str.strip()
    df["email"] = df["email"].astype(str).str.strip().str.lower()
    df["phone"] = df["phone"].astype(str).str.strip()

    # Drop rows missing required fields
    df = df.dropna(subset=["borrower_name", "email"])
    df = df[df["borrower_name"].str.len() >= 2]
    df = df[df["email"].str.contains("@", na=False)]

    # Deduplicate by email (keep first occurrence)
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["email"], keep="first")
    dupes = before_dedup - len(df)
    if dupes:
        logger.warning("Dropped %d duplicate borrower emails during transform", dupes)

    dropped = original_count - len(df)
    logger.info(
        "Borrowers transform: %d in → %d out (%d dropped)", original_count, len(df), dropped
    )
    return df.reset_index(drop=True)


def transform_transactions(df: pd.DataFrame) -> pd.DataFrame:
    original_count = len(df)

    # Strip whitespace
    df["book_isbn"] = df["book_isbn"].astype(str).str.strip()
    df["borrower_email"] = df["borrower_email"].astype(str).str.strip().str.lower()

    # Parse dates
    df["borrow_date"] = pd.to_datetime(df["borrow_date"], errors="coerce")
    df["return_date"] = pd.to_datetime(df["return_date"], errors="coerce")

    # Drop rows missing required fields
    df = df.dropna(subset=["book_isbn", "borrower_email", "borrow_date"])
    df = df[df["book_isbn"].str.len() >= 10]
    df = df[df["borrower_email"].str.contains("@", na=False)]

    # Validate: return_date must be after borrow_date when present
    mask_invalid_return = df["return_date"].notna() & (df["return_date"] <= df["borrow_date"])
    if mask_invalid_return.any():
        count = mask_invalid_return.sum()
        logger.warning("Dropping %d transactions where return_date <= borrow_date", count)
        df = df[~mask_invalid_return]

    # Remove exact duplicates
    before_dedup = len(df)
    df = df.drop_duplicates(keep="first")
    dupes = before_dedup - len(df)
    if dupes:
        logger.warning("Dropped %d exact duplicate transaction rows", dupes)

    dropped = original_count - len(df)
    logger.info(
        "Transactions transform: %d in → %d out (%d dropped)",
        original_count,
        len(df),
        dropped,
    )
    return df.reset_index(drop=True)


def transform_all(
    raw: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    return {
        "books": transform_books(raw["books"].copy()),
        "borrowers": transform_borrowers(raw["borrowers"].copy()),
        "transactions": transform_transactions(raw["transactions"].copy()),
    }
