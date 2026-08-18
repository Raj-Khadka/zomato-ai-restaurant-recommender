"""Tests for Phase 3: Integrate."""

import pandas as pd

from src.data_loading import load_processed
from src.integrate import get_candidates, load_candidates


class TestGetCandidates:
    def test_returns_dataframe(self):
        df = load_processed()
        result = get_candidates("Bellandur", 2000, df)
        assert isinstance(result, pd.DataFrame)

    def test_filters_by_city(self):
        df = load_processed()
        result = get_candidates("Bellandur", 50000, df)
        assert (result["city"] == "Bellandur").all()

    def test_filters_by_price(self):
        df = load_processed()
        result = get_candidates("Bellandur", 1000, df)
        assert (result["avg_cost_for_two"] <= 1000).all()

    def test_sorted_by_rating_desc(self):
        df = load_processed()
        result = get_candidates("Bellandur", 50000, df)
        ratings = result["aggregate_rating"].tolist()
        assert ratings == sorted(ratings, reverse=True)

    def test_deduplicates(self):
        df = load_processed()
        result = get_candidates("Bellandur", 50000, df)
        # Check no duplicate restaurant_name + locality pairs
        dupes = result.duplicated(subset=["restaurant_name", "locality"]).sum()
        assert dupes == 0

    def test_case_insensitive_city(self):
        df = load_processed()
        result1 = get_candidates("bellandur", 2000, df)
        result2 = get_candidates("BELLANDUR", 2000, df)
        result3 = get_candidates("Bellandur", 2000, df)
        assert len(result1) == len(result2) == len(result3)

    def test_empty_result(self):
        df = load_processed()
        result = get_candidates("NonExistentCity", 2000, df)
        assert len(result) == 0

    def test_normalizes_city_name(self):
        df = load_processed()
        # Koramangala maps to "Koramangala 4Th Block"
        result = get_candidates("koramangala", 50000, df)
        if len(result) > 0:
            assert (result["city"] == "Koramangala 4Th Block").all()


class TestLoadCandidates:
    def test_convenience_function(self):
        result = load_candidates("Bellandur", 2000)
        assert isinstance(result, pd.DataFrame)
        assert (result["city"] == "Bellandur").all()
