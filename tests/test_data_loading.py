"""Tests for Phase 1: Data Loading."""

from pathlib import Path

import pandas as pd
import pytest

from src.data_loading import get_data_path, load_processed
from src.data_loading.schema import (
    TARGET_COLUMNS,
    clean_city,
    clean_price,
    parse_rating,
    validate_row,
)


class TestSchema:
    def test_clean_city_basic(self):
        assert clean_city("bangalore") == "Bangalore"
        assert clean_city("BANGALORE") == "Bangalore"
        assert clean_city("  Bangalore  ") == "Bangalore"

    def test_clean_city_aliases(self):
        assert clean_city("bengaluru") == "Bangalore"
        assert clean_city("mumbai") == "Mumbai"
        assert clean_city("delhi") == "New Delhi"
        assert clean_city("chennai") == "Chennai"

    def test_clean_price(self):
        assert clean_price(100) == 100.0
        assert clean_price("100") == 100.0
        assert clean_price("1,000") == 1000.0
        assert clean_price("₹1,000") == 1000.0
        assert clean_price(None) == 0.0
        assert clean_price("invalid") == 0.0

    def test_parse_rating(self):
        assert parse_rating("4.1/5") == 4.1
        assert parse_rating("4.5") == 4.5
        assert parse_rating(4.2) == 4.2
        assert parse_rating(None) == 0.0
        assert parse_rating("invalid") == 0.0

    def test_validate_row(self):
        # Valid row (using TARGET_COLUMNS names)
        valid = {col: "test" if col != "votes" else 10 for col in TARGET_COLUMNS}
        valid["votes"] = 10
        assert validate_row(valid) is True

        # Missing critical field
        invalid = valid.copy()
        invalid["restaurant_name"] = ""
        assert validate_row(invalid) is False


class TestDataLoading:
    def test_processed_data_exists(self):
        """Test that processed data file exists."""
        path = get_data_path()
        assert Path(path).exists(), f"Data file not found at {path}"

    def test_load_processed(self):
        """Test loading processed data."""
        df = load_processed()
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert list(df.columns) == TARGET_COLUMNS

    def test_data_quality(self):
        """Basic data quality checks."""
        df = load_processed()
        # No nulls in critical columns
        assert df["restaurant_name"].notna().all()
        assert df["city"].notna().all()
        assert df["votes"].notna().all()
        # Ratings in valid range (allow NaN which gets parsed as 0)
        ratings = df["aggregate_rating"].dropna()
        assert (ratings >= 0).all()
        assert (ratings <= 5).all()
        # Prices non-negative (allow NaN)
        prices = df["avg_cost_for_two"].dropna()
        assert (prices >= 0).all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
