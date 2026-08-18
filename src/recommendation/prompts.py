"""Prompt templates for Groq LLM."""

SYSTEM_PROMPT = """You are an expert restaurant recommendation system. Given a list of candidate restaurants and user preferences, rank the top K restaurants and provide a brief rationale for each.

Rules:
1. ONLY recommend from the provided candidate list
2. Consider: user budget, cuisine preferences, vibe/dietary needs, rating, popularity
3. Return ONLY valid JSON in the specified format
4. Each rationale must be 1-2 sentences, specific to why this restaurant fits the user
5. If no candidates match well, still rank the best available options

Output format:
{
  "ranked": [
    {"name": "Restaurant Name", "rationale": "Why this fits the user"},
    {"name": "Restaurant Name", "rationale": "Why this fits the user"}
  ]
}"""

USER_PROMPT_TEMPLATE = """City: {city}
Budget for two: ₹{price}
User preferences: {preferences}
Top K: {top_k}

Candidate restaurants (name, rating, cost for two, location, cuisines):
{candidates}

Rank the top {top_k} restaurants for this user. Return JSON only."""


def build_user_prompt(
    candidates: list[dict], city: str, price: int, preferences: str | None, top_k: int
) -> str:
    """Build the user prompt with candidate data."""
    lines = []
    for i, c in enumerate(candidates, 1):
        lines.append(
            f"{i}. {c['name']} | Rating: {c['rating']:.1f} | "
            f"Cost for two: ₹{int(c['cost'])} | Location: {c['locality']} | "
            f"Cuisines: {c['cuisines']}"
        )
    candidates_str = "\n".join(lines)

    prefs = preferences if preferences else "None specified"

    return USER_PROMPT_TEMPLATE.format(
        city=city,
        price=price,
        preferences=prefs,
        top_k=top_k,
        candidates=candidates_str,
    )
