"""Integrate - Filter dataset by city and price."""

import pandas as pd

from src.data_loading import load_processed
from src.user_input import normalize_city


def get_candidates(city: str, max_price: int, df: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Filter restaurants by city and max price for two.

    Args:
        city: City/locality name (will be normalized)
        max_price: Maximum budget for two people in INR
        df: Optional pre-loaded DataFrame

    Returns:
        Filtered DataFrame sorted by rating descending
    """
    if df is None:
        df = load_processed()

    norm_city = normalize_city(city)

    # Filter by city (exact match on normalized city)
    city_mask = df["city"] == norm_city

    # Filter by price
    price_mask = df["avg_cost_for_two"] <= max_price

    candidates = df[city_mask & price_mask].copy()

    # Deduplicate: keep highest rated entry per restaurant_name + locality
    candidates = candidates.sort_values(
        by=["aggregate_rating", "votes"], ascending=[False, False]
    ).drop_duplicates(subset=["restaurant_name", "locality"], keep="first")

    # Sort again after deduplication
    candidates = candidates.sort_values(by=["aggregate_rating", "votes"], ascending=[False, False])

    return candidates


def load_candidates(city: str, max_price: int) -> pd.DataFrame:
    """Convenience function: load data and filter in one call."""
    df = load_processed()
    return get_candidates(city, max_price, df)
