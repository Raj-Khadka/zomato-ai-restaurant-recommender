"""Load, clean, and persist the Zomato dataset from Hugging Face."""

import hashlib
import logging
import os
from pathlib import Path

import pandas as pd
from datasets import load_dataset

from .schema import (
    TARGET_COLUMNS,
    clean_city,
    clean_price,
    get_data_path,
    parse_rating,
    validate_row,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATASET_REPO = "ManikaSaini/zomato-restaurant-recommendation"
DATASET_REVISION = "main"
MAX_ROWS = int(os.getenv("BOOTSTRAP_MAX_ROWS", "50000"))


def download_dataset() -> pd.DataFrame:
    """Download the dataset from Hugging Face and return as DataFrame."""
    logger.info(f"Downloading dataset {DATASET_REPO} (revision: {DATASET_REVISION})...")
    ds = load_dataset(DATASET_REPO, split="train", revision=DATASET_REVISION)
    df = ds.to_pandas()
    logger.info(f"Downloaded {len(df)} rows")
    return df


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate the dataframe, mapping to target schema."""
    logger.info("Cleaning dataframe...")

    df = df.copy()

    mapped = pd.DataFrame()
    mapped["restaurant_id"] = df["url"].apply(
        lambda x: int(hashlib.md5(str(x).encode()).hexdigest()[:8], 16) if pd.notna(x) else 0
    )
    mapped["restaurant_name"] = df["name"].fillna("").astype(str).str.strip()
    mapped["city"] = df["listed_in(city)"].fillna("").astype(str).apply(clean_city)
    mapped["locality"] = df["location"].fillna("").astype(str).str.strip()
    mapped["address"] = df["address"].fillna("").astype(str).str.strip()
    mapped["cuisines"] = df["cuisines"].fillna("").astype(str).str.strip()
    mapped["avg_cost_for_two"] = df["approx_cost(for two people)"].apply(clean_price)
    mapped["aggregate_rating"] = df["rate"].apply(parse_rating)
    mapped["votes"] = pd.to_numeric(df["votes"], errors="coerce").fillna(0).astype("int64")
    mapped["has_table_booking"] = df["book_table"].fillna("No").astype(str).str.strip()
    mapped["has_online_delivery"] = df["online_order"].fillna("No").astype(str).str.strip()
    mapped["rest_type"] = df["rest_type"].fillna("").astype(str).str.strip()
    mapped["dish_liked"] = df["dish_liked"].fillna("").astype(str).str.strip()
    mapped["url"] = df["url"].fillna("").astype(str).str.strip()

    initial_len = len(mapped)
    mapped = mapped[mapped.apply(validate_row, axis=1)]
    dropped = initial_len - len(mapped)
    if dropped > 0:
        logger.warning(f"Dropped {dropped} rows with missing critical fields")

    mapped = mapped[TARGET_COLUMNS]

    if len(mapped) > MAX_ROWS:
        mapped = mapped.nlargest(MAX_ROWS, "aggregate_rating")
        logger.info(f"Trimmed to top {MAX_ROWS} rows by rating")

    logger.info(f"Final dataframe: {len(mapped)} rows, {len(mapped.columns)} columns")
    return mapped


def save_parquet(df: pd.DataFrame, path: str | None = None) -> str:
    """Save dataframe to Parquet format."""
    if path is None:
        path = get_data_path()

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    logger.info(f"Saved {len(df)} rows to {path}")
    return path


def load_processed(path: str | None = None) -> pd.DataFrame:
    """Load the processed parquet file."""
    if path is None:
        path = get_data_path()

    if not Path(path).exists():
        raise FileNotFoundError(f"Processed data not found at {path}. Run main() first.")

    df = pd.read_parquet(path)
    logger.info(f"Loaded {len(df)} rows from {path}")
    return df


def main() -> pd.DataFrame:
    """Main pipeline: download, clean, save."""
    logger.info("Starting Phase 1: Data Loading")
    df = download_dataset()
    df = clean_dataframe(df)
    save_parquet(df)
    logger.info("Phase 1 complete")
    return df


if __name__ == "__main__":
    main()
