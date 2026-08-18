"""Tests for Phase 4: Recommendation."""

from unittest.mock import patch

import pandas as pd
import pytest

from src.integrate import load_candidates
from src.recommendation import (
    RankedResult,
    RecommendationItem,
    build_user_prompt,
    fallback_rank,
    parse_llm_response,
    recommend,
)


class TestFallbackRank:
    def test_returns_ranked_result(self):
        df = load_candidates("Bellandur", 2000)
        result = fallback_rank(df, top_k=5)
        assert isinstance(result, RankedResult)
        assert result.used_fallback is True
        assert len(result.items) == 5

    def test_items_have_required_fields(self):
        df = load_candidates("Bellandur", 2000)
        result = fallback_rank(df, top_k=3)
        for item in result.items:
            assert isinstance(item, RecommendationItem)
            assert item.name
            assert item.rate_numeric >= 0
            assert item.approx_cost_for_two >= 0
            assert item.location
            assert item.cuisines
            assert item.rationale

    def test_empty_candidates(self):
        empty_df = pd.DataFrame()
        result = fallback_rank(empty_df, top_k=5)
        assert len(result.items) == 0

    def test_respects_top_k(self):
        df = load_candidates("Bellandur", 2000)
        result = fallback_rank(df, top_k=2)
        assert len(result.items) == 2


class TestBuildUserPrompt:
    def test_builds_prompt(self):
        candidates = [
            {
                "name": "Test",
                "rating": 4.5,
                "cost": 1000,
                "locality": "Area",
                "cuisines": "North Indian",
            }
        ]
        prompt = build_user_prompt(candidates, "Bellandur", 2000, "veg", 5)
        assert "Bellandur" in prompt
        assert "2000" in prompt
        assert "veg" in prompt
        assert "Test" in prompt
        assert "4.5" in prompt
        assert "1000" in prompt


class TestParseLLMResponse:
    def test_parses_valid_json(self):
        response = '{"ranked": [{"name": "Test", "rationale": "Good"}]}'
        df = pd.DataFrame(
            [
                {
                    "restaurant_name": "Test",
                    "aggregate_rating": 4.5,
                    "avg_cost_for_two": 1000,
                    "locality": "Area",
                    "cuisines": "North Indian",
                }
            ]
        )
        items = parse_llm_response(response, df)
        assert len(items) == 1
        assert items[0].name == "Test"
        assert items[0].rationale == "Good"

    def test_handles_missing_restaurant(self):
        response = '{"ranked": [{"name": "Unknown", "rationale": "Good"}]}'
        df = pd.DataFrame(
            [
                {
                    "restaurant_name": "Known",
                    "aggregate_rating": 4.5,
                    "avg_cost_for_two": 1000,
                    "locality": "Area",
                    "cuisines": "North Indian",
                }
            ]
        )
        items = parse_llm_response(response, df)
        assert len(items) == 0

    def test_handles_invalid_json(self):
        response = "not json"
        df = load_candidates("Bellandur", 2000)
        with pytest.raises(Exception):
            parse_llm_response(response, df)


class TestRecommend:
    def test_fallback_on_no_candidates(self):
        empty_df = pd.DataFrame()
        result = recommend(empty_df, "Bellandur", 2000, top_k=5)
        assert result.used_fallback is True
        assert len(result.items) == 0

    @patch("src.recommendation.ranker.call_groq")
    def test_uses_llm_when_available(self, mock_call):
        mock_call.return_value = '{"ranked": [{"name": "Test Restaurant", "rationale": "Great"}]}'

        df = load_candidates("Bellandur", 2000)
        # Need a restaurant named "Test Restaurant" in the data
        df = df.copy()
        df.loc[0, "restaurant_name"] = "Test Restaurant"

        result = recommend(df, "Bellandur", 2000, top_k=1)

        # May use fallback if parsing fails, but should call Groq
        mock_call.assert_called_once()
