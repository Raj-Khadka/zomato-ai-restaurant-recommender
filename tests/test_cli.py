"""Tests for Phase 5: CLI Display."""

from contextlib import redirect_stdout
from io import StringIO

import pytest

from src.user_input import UserInput
from src.recommendation import RankedResult, RecommendationItem
from src.cli import print_empty, print_summary, print_table, run_cli_pipeline


class TestPrintSummary:
    def test_prints_summary(self):
        inp = UserInput(city="Bellandur", price=2000, preferences="veg", top_k=5)
        buf = StringIO()
        with redirect_stdout(buf):
            print_summary(inp)
        output = buf.getvalue()
        assert "Bellandur" in output
        assert "2,000" in output
        assert "veg" in output
        assert "5" in output


class TestPrintTable:
    def test_prints_items(self):
        items = [
            RecommendationItem(
                name="Test Restaurant",
                rate_numeric=4.5,
                approx_cost_for_two=1500,
                location="Bellandur",
                cuisines="North Indian",
                rationale="Great place",
            )
        ]
        result = RankedResult(items=items, used_fallback=False)
        buf = StringIO()
        with redirect_stdout(buf):
            print_table(result.items, result.used_fallback)
        output = buf.getvalue()
        assert "Test Restaurant" in output
        assert "4.5" in output
        assert "1,500" in output
        assert "Great place" in output

    def test_shows_fallback_notice(self):
        items = [
            RecommendationItem(
                name="Test",
                rate_numeric=4.5,
                approx_cost_for_two=1500,
                location="Bellandur",
                cuisines="North Indian",
                rationale="Good",
            )
        ]
        result = RankedResult(items=items, used_fallback=True)
        buf = StringIO()
        with redirect_stdout(buf):
            print_table(result.items, result.used_fallback)
        output = buf.getvalue()
        assert "fallback" in output.lower()


class TestPrintEmpty:
    def test_prints_empty_message(self):
        buf = StringIO()
        with redirect_stdout(buf):
            print_empty()
        output = buf.getvalue()
        assert "No restaurants found" in output


class TestRunCLIPipeline:
    @pytest.mark.skip(reason="Integration test - requires data")
    def test_pipeline_runs(self):
        inp = UserInput(city="Bellandur", price=2000, top_k=3)
        result, used_fallback = run_cli_pipeline(inp)
        assert result is not None
        assert isinstance(used_fallback, bool)
