"""Structured pipeline for API - reuses Phase 1-4 logic."""

from src.user_input import APIResponse, RecommendationItem, UserInput
from src.integrate import load_candidates
from src.recommendation import RankedResult, recommend


def run_pipeline_structured(input_data: UserInput) -> APIResponse:
    """
    Run the full recommendation pipeline and return structured API response.

    Args:
        input_data: Validated user input

    Returns:
        APIResponse with recommendations
    """
    candidates = load_candidates(input_data.city, input_data.price)

    summary = {
        "city": input_data.city,
        "max_price_for_two": input_data.price,
        "preferences": input_data.preferences,
    }

    if candidates.empty:
        return APIResponse(
            ok=True,
            summary=summary,
            used_fallback=True,
            items=[],
            message="No restaurants found matching your criteria. Try increasing your budget or checking the location.",
        )

    result: RankedResult = recommend(
        candidates=candidates,
        city=input_data.city,
        price=input_data.price,
        preferences=input_data.preferences,
        top_k=input_data.top_k,
    )

    # Convert to API response items
    items = [
        RecommendationItem(
            name=item.name,
            rate_numeric=item.rate_numeric,
            approx_cost_for_two=item.approx_cost_for_two,
            location=item.location,
            cuisines=item.cuisines,
            rationale=item.rationale,
        )
        for item in result.items
    ]

    return APIResponse(
        ok=True,
        summary=summary,
        used_fallback=result.used_fallback,
        items=items,
    )
