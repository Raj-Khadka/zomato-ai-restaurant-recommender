"""Tests for Phase 2: User Input."""

import pytest
from pydantic import ValidationError

from src.user_input import (
    APIResponse,
    RecommendationItem,
    UserInput,
    normalize_city,
    sanitize_preferences,
    validate_input,
)


class TestNormalizeCity:
    def test_basic(self):
        assert normalize_city("bangalore") == "Bangalore"
        assert normalize_city("  BANGALORE  ") == "Bangalore"

    def test_aliases(self):
        assert normalize_city("bengaluru") == "Bangalore"
        assert normalize_city("koramangala") == "Koramangala 4Th Block"
        assert normalize_city("indiranagar") == "Indiranagar"

    def test_unknown_city(self):
        assert normalize_city("unknown") == "Unknown"


class TestSanitizePreferences:
    def test_none(self):
        assert sanitize_preferences(None) is None

    def test_empty(self):
        assert sanitize_preferences("") is None
        assert sanitize_preferences("   ") is None

    def test_strips(self):
        assert sanitize_preferences("  vegetarian  ") == "vegetarian"

    def test_removes_special_chars(self):
        assert sanitize_preferences("<script>") == "script"
        assert sanitize_preferences('test"quote') == "testquote"

    def test_truncates(self):
        long_prefs = "a" * 600
        result = sanitize_preferences(long_prefs)
        assert len(result) == 500


class TestUserInput:
    def test_valid_input(self):
        inp = UserInput(city="Bellandur", price=2000, preferences="veg", top_k=5)
        assert inp.city == "Bellandur"
        assert inp.price == 2000
        assert inp.preferences == "veg"
        assert inp.top_k == 5

    def test_defaults(self):
        inp = UserInput(city="Bellandur", price=2000)
        assert inp.top_k == 10
        assert inp.preferences is None

    def test_invalid_price_zero(self):
        with pytest.raises(ValidationError):
            UserInput(city="Bellandur", price=0)

    def test_invalid_price_negative(self):
        with pytest.raises(ValidationError):
            UserInput(city="Bellandur", price=-100)

    def test_invalid_price_too_high(self):
        with pytest.raises(ValidationError):
            UserInput(city="Bellandur", price=100000)

    def test_invalid_empty_city(self):
        with pytest.raises(ValidationError):
            UserInput(city="", price=2000)

    def test_city_stripped(self):
        inp = UserInput(city="  Bellandur  ", price=2000)
        assert inp.city == "Bellandur"


class TestValidateInput:
    def test_normalizes_city(self):
        inp = validate_input("koramangala", 2000)
        assert inp.city == "Koramangala 4Th Block"

    def test_sanitizes_preferences(self):
        inp = validate_input("Bellandur", 2000, "  vegetarian  ")
        assert inp.preferences == "vegetarian"

    def test_default_top_k(self):
        inp = validate_input("Bellandur", 2000)
        assert inp.top_k == 10


class TestRecommendationItem:
    def test_creation(self):
        item = RecommendationItem(
            name="Test",
            rate_numeric=4.5,
            approx_cost_for_two=1000,
            location="Bellandur",
            cuisines="North Indian",
            rationale="Great place",
        )
        assert item.name == "Test"
        assert item.rate_numeric == 4.5


class TestAPIResponse:
    def test_success_response(self):
        resp = APIResponse(
            ok=True,
            summary={"city": "Bellandur", "max_price_for_two": 2000},
            used_fallback=False,
            items=[],
        )
        assert resp.ok is True
        assert resp.error is None

    def test_error_response(self):
        resp = APIResponse(ok=False, error="Invalid input")
        assert resp.ok is False
        assert resp.error == "Invalid input"
