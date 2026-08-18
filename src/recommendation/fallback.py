"""Deterministic fallback ranker."""

from dataclasses import dataclass

import pandas as pd


@dataclass
class RecommendationItem:
    """Single recommendation item."""

    name: str
    rate_numeric: float
    approx_cost_for_two: int
    location: str
    cuisines: str
    rationale: str


@dataclass
class RankedResult:
    """Ranked results with fallback flag."""

    items: list[RecommendationItem]
    used_fallback: bool


def fallback_rank(
    candidates: pd.DataFrame, top_k: int, preferences: str | None = None
) -> RankedResult:
    """
    Deterministic fallback ranking by rating and votes.

    Args:
        candidates: DataFrame with candidate restaurants
        top_k: Number of recommendations to return
        preferences: User preferences (unused in fallback, kept for interface compatibility)

    Returns:
        RankedResult with items and used_fallback=True
    """
    if candidates.empty:
        return RankedResult(items=[], used_fallback=True)

    # Take top_k
    top = candidates.head(top_k)

    items = []
    for _, row in top.iterrows():
        items.append(
            RecommendationItem(
                name=row["restaurant_name"],
                rate_numeric=float(row["aggregate_rating"]),
                approx_cost_for_two=int(row["avg_cost_for_two"]),
                location=row["locality"],
                cuisines=row["cuisines"],
                rationale=f"Highly rated ({row['aggregate_rating']:.1f}/5) with {int(row['votes'])} reviews. "
                f"Serves {row['cuisines']}.",
            )
        )

    return RankedResult(items=items, used_fallback=True)
