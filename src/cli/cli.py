"""CLI pipeline - connects Phase 1-4 for command-line use."""

import argparse
import sys

from src.user_input import UserInput, validate_input
from src.integrate import load_candidates
from src.recommendation import recommend
from src.cli.format import print_summary, print_table


def run_cli_pipeline(input_data: UserInput):
    """Run the full recommendation pipeline."""
    print(f"\n🔍 Searching for restaurants in {input_data.city} under ₹{input_data.price:,}...")

    candidates = load_candidates(input_data.city, input_data.price)

    if candidates.empty:
        return None, True

    print(f"   Found {len(candidates)} candidates, ranking top {input_data.top_k}...")

    result = recommend(
        candidates=candidates,
        city=input_data.city,
        price=input_data.price,
        preferences=input_data.preferences,
        top_k=input_data.top_k,
    )

    return result, result.used_fallback


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Zomato AI Restaurant Recommender",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.cli.cli --city Bellandur --price 2000
  python -m src.cli.cli -c "Koramangala" -p 1500 --prefs "vegetarian, quiet"
  python -m src.cli.cli --city Indiranagar --price 3000 --top-k 5
        """,
    )
    parser.add_argument("-c", "--city", required=True, help="City or locality name")
    parser.add_argument("-p", "--price", type=int, required=True, help="Max budget for two (INR)")
    parser.add_argument(
        "--prefs",
        "--preferences",
        dest="preferences",
        help="Optional preferences (cuisine, vibe, dietary)",
    )
    parser.add_argument(
        "-k", "--top-k", type=int, default=10, help="Number of recommendations (default: 10)"
    )

    args = parser.parse_args()

    try:
        input_data = validate_input(
            city=args.city,
            price=args.price,
            preferences=args.preferences,
            top_k=args.top_k,
        )
    except Exception as e:
        print(f"❌ Invalid input: {e}", file=sys.stderr)
        sys.exit(1)

    print_summary(input_data)

    result, used_fallback = run_cli_pipeline(input_data)

    if result is None:
        print_empty()
        sys.exit(0)

    print_table(result.items, used_fallback)

    print("=" * 60)
    print("Enjoy your meal! 🍽️")


def print_empty():
    from src.cli.format import print_empty as _print_empty

    _print_empty()


if __name__ == "__main__":
    main()
