"""Tests for fundamental analysis module."""

from app.analysis.fundamental import analyze_fundamentals


class TestAnalyzeFundamentals:
    def test_returns_score_dict(self):
        result = analyze_fundamentals("AAPL")
        assert "score" in result
        assert "metrics" in result
        assert "summary" in result

    def test_score_in_valid_range(self):
        result = analyze_fundamentals("AAPL")
        assert -1.0 <= result["score"] <= 1.0

    def test_invalid_symbol_returns_zero(self):
        result = analyze_fundamentals("ZZZZNOTREAL999")
        assert result["score"] == 0.0

    def test_has_sector_info(self):
        result = analyze_fundamentals("AAPL")
        assert "sector" in result
