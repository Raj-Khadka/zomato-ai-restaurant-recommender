"""CLI output formatting."""

from src.user_input import UserInput
from src.recommendation import RecommendationItem


def print_summary(input_data: UserInput) -> None:
    """Print search summary."""
    print("\n" + "=" * 60)
    print("🍽️  Zomato AI Restaurant Recommender")
    print("=" * 60)
    print(f"📍 Location: {input_data.city}")
    print(f"💰 Budget for two: ₹{input_data.price:,}")
    if input_data.preferences:
        print(f"🎯 Preferences: {input_data.preferences}")
    print(f"🔢 Top results: {input_data.top_k}")
    print("-" * 60)


def print_table(items: list[RecommendationItem], used_fallback: bool) -> None:
    """Print recommendations as a formatted table."""
    if not items:
        print_empty()
        return

    if used_fallback:
        print("⚠️  Using fallback ranking (LLM unavailable)")
    else:
        print("✨ Ranked by AI")
    print()

    for i, item in enumerate(items, 1):
        print(f"{i}. {item.name}")
        print(
            f"   ⭐ {item.rate_numeric:.1f}/5  |  💰 ₹{item.approx_cost_for_two:,} for two  |  📍 {item.location}"
        )
        print(f"   🍽️  {item.cuisines}")
        print(f"   💡 {item.rationale}")
        print()


def print_empty() -> None:
    """Print empty state message."""
    print("\n😔 No restaurants found matching your criteria.")
    print("   Try increasing your budget or checking the location spelling.")
