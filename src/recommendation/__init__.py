"""Recommendation - Groq LLM ranking with fallback."""

from .fallback import RankedResult, RecommendationItem, fallback_rank
from .groq_client import GroqError, call_groq
from .prompts import SYSTEM_PROMPT
from .ranker import build_user_prompt, parse_llm_response, recommend

__all__ = [
    "recommend",
    "parse_llm_response",
    "build_user_prompt",
    "fallback_rank",
    "RankedResult",
    "RecommendationItem",
    "call_groq",
    "GroqError",
    "SYSTEM_PROMPT",
]
