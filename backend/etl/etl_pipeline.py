"""
ETL Pipeline Orchestrator

Runs the full Extract → Transform → Load pipeline for the Library Management System.

Usage (from backend/ directory):
    python -m etl.etl_pipeline

The pipeline:
  1. Extract  – reads books.csv, borrowers.csv, transactions.csv from datasets/
  2. Transform – cleans data: removes duplicates, handles missing values, parses dates
  3. Load      – upserts core tables, updates book availability, refreshes analytics tables
"""

import logging
import sys
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("etl_pipeline")


def run_pipeline() -> bool:
    """Execute the full ETL pipeline. Returns True on success."""
    logger.info("=" * 60)
    logger.info("Library Management System – ETL Pipeline Starting")
    logger.info("=" * 60)

    total_start = time.time()

    # ── Stage 1: Extract ────────────────────────────────────────────
    logger.info("[1/3] EXTRACT – Reading CSV datasets...")
    stage_start = time.time()
    try:
        from etl.extract import extract_all
        raw = extract_all()
        elapsed = time.time() - stage_start
        total_extracted = sum(len(df) for df in raw.values())
        logger.info(
            "[1/3] EXTRACT done – %d records extracted in %.2fs",
            total_extracted,
            elapsed,
        )
        logger.info(
            "      Books: %d | Borrowers: %d | Transactions: %d",
            len(raw["books"]),
            len(raw["borrowers"]),
            len(raw["transactions"]),
        )
    except FileNotFoundError as exc:
        logger.error("[1/3] EXTRACT failed – dataset file not found: %s", exc)
        return False
    except Exception as exc:
        logger.error("[1/3] EXTRACT failed: %s", exc, exc_info=True)
        return False

    # ── Stage 2: Transform ──────────────────────────────────────────
    logger.info("[2/3] TRANSFORM – Cleaning and validating data...")
    stage_start = time.time()
    try:
        from etl.transform import transform_all
        clean = transform_all(raw)
        elapsed = time.time() - stage_start
        total_clean = sum(len(df) for df in clean.values())
        total_dropped = total_extracted - total_clean
        logger.info(
            "[2/3] TRANSFORM done – %d clean records in %.2fs (%d dropped)",
            total_clean,
            elapsed,
            total_dropped,
        )
        logger.info(
            "      Books: %d | Borrowers: %d | Transactions: %d",
            len(clean["books"]),
            len(clean["borrowers"]),
            len(clean["transactions"]),
        )
    except Exception as exc:
        logger.error("[2/3] TRANSFORM failed: %s", exc, exc_info=True)
        return False

    # ── Stage 3: Load ───────────────────────────────────────────────
    logger.info("[3/3] LOAD – Persisting data and computing analytics...")
    stage_start = time.time()
    try:
        # Ensure DB tables exist before loading
        from app.core.database import init_db
        init_db()

        from etl.load import load_all
        summary = load_all(clean)
        elapsed = time.time() - stage_start

        if summary["status"] == "failed":
            logger.error("[3/3] LOAD failed: %s", summary["error"])
            return False

        logger.info(
            "[3/3] LOAD done in %.2fs – Books: %d | Borrowers: %d | Transactions: %d",
            elapsed,
            summary["books_loaded"],
            summary["borrowers_loaded"],
            summary["transactions_loaded"],
        )
    except Exception as exc:
        logger.error("[3/3] LOAD failed: %s", exc, exc_info=True)
        return False

    total_elapsed = time.time() - total_start
    logger.info("=" * 60)
    logger.info("ETL Pipeline completed successfully in %.2fs", total_elapsed)
    logger.info("Analytics tables refreshed: book_borrow, category, monthly_trend, overdue")
    logger.info("=" * 60)
    return True


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)
