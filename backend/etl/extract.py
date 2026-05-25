"""
ETL Extract Stage
Reads raw CSV datasets from the datasets/ folder into Pandas DataFrames.
"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

DATASETS_DIR = Path(__file__).resolve().parent.parent.parent / "datasets"


def extract_books() -> pd.DataFrame:
    path = DATASETS_DIR / "books.csv"
    logger.info("Extracting books from %s", path)
    df = pd.read_csv(path, dtype=str)
    logger.info("Extracted %d book records", len(df))
    return df


def extract_borrowers() -> pd.DataFrame:
    path = DATASETS_DIR / "borrowers.csv"
    logger.info("Extracting borrowers from %s", path)
    df = pd.read_csv(path, dtype=str)
    logger.info("Extracted %d borrower records", len(df))
    return df


def extract_transactions() -> pd.DataFrame:
    path = DATASETS_DIR / "transactions.csv"
    logger.info("Extracting transactions from %s", path)
    df = pd.read_csv(path, dtype=str)
    logger.info("Extracted %d transaction records", len(df))
    return df


def extract_all() -> dict[str, pd.DataFrame]:
    return {
        "books": extract_books(),
        "borrowers": extract_borrowers(),
        "transactions": extract_transactions(),
    }
