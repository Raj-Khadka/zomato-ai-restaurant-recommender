"""Main ranking logic - Groq LLM with fallback."""

import json
import logging

import pandas as pd

from .fallback import RankedResult, RecommendationItem, fallback_rank
from .groq_client import GroqError, call_groq
from .prompts import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

MAX_CANDIDATES_FOR_LLM = 40


def parse_llm_response(response: str, candidates: pd.DataFrame) -> list[RecommendationItem]:
    """Parse LLM JSON response into RecommendationItems."""
    try:
        data = json.loads(response)
        ranked = data.get("ranked", [])
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse LLM JSON: {e}")
        raise

    # Build lookup for candidate data
    candidate_lookup = {}
    for _, row in candidates.iterrows():
        candidate_lookup[row["restaurant_name"]] = {
            "rating": float(row["aggregate_rating"]),
            "cost": int(row["avg_cost_for_two"]),
            "locality": row["locality"],
            "cuisines": row["cuisines"],
        }

    items = []
    for item in ranked:
        name = item.get("name", "")
        rationale = item.get("rationale", "Recommended by AI")

        # Find matching candidate data
        candidate_data = candidate_lookup.get(name)
        if not candidate_data:
            logger.warning(f"LLM recommended unknown restaurant: {name}")
            continue

        items.append(
            RecommendationItem(
                name=name,
                rate_numeric=candidate_data["rating"],
                approx_cost_for_two=candidate_data["cost"],
                location=candidate_data["locality"],
                cuisines=candidate_data["cuisines"],
                rationale=rationale,
            )
        )

    return items


def recommend(
    candidates: pd.DataFrame,
    city: str,
    price: int,
    preferences: str | None = None,
    top_k: int = 10,
) -> RankedResult:
    """
    Rank candidates using Groq LLM with deterministic fallback.

    Args:
        candidates: DataFrame of candidate restaurants
        city: City/locality name
        price: Max budget for two
        preferences: Optional user preferences
        top_k: Number of recommendations to return

    Returns:
        RankedResult with ranked items and fallback flag
    """
    if candidates.empty:
        logger.warning("No candidates provided")
        return RankedResult(items=[], used_fallback=True)

    # Limit candidates for LLM context
    llm_candidates = candidates.head(MAX_CANDIDATES_FOR_LLM)

    # Build prompt
    user_prompt = build_user_prompt(
        candidates=[
            {
                "name": row["restaurant_name"],
                "rating": float(row["aggregate_rating"]),
                "cost": int(row["avg_cost_for_two"]),
                "locality": row["locality"],
                "cuisines": row["cuisines"],
            }
            for _, row in llm_candidates.iterrows()
        ],
        city=city,
        price=price,
        preferences=preferences,
        top_k=top_k,
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

    try:
        response = call_groq(messages)
        items = parse_llm_response(response, llm_candidates)

        if not items:
            logger.warning("LLM returned no valid items, using fallback")
            return fallback_rank(candidates, top_k, preferences)

        logger.info(f"LLM returned {len(items)} recommendations")
        return RankedResult(items=items, used_fallback=False)

    except GroqError as e:
        logger.warning(f"Groq error, using fallback: {e}")
        return fallback_rank(candidates, top_k, preferences)
    except Exception as e:
        logger.warning(f"Unexpected error, using fallback: {e}")
        return fallback_rank(candidates, top_k, preferences)
