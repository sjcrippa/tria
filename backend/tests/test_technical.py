"""Tests for technical analysis engine."""

import pandas as pd
import numpy as np
from app.analysis.technical import compute_indicators, generate_technical_score


def _make_ohlcv(n: int = 100, base_price: float = 100.0) -> pd.DataFrame:
    """Generate synthetic OHLCV data for testing."""
    np.random.seed(42)
    close = base_price + np.cumsum(np.random.randn(n) * 2)
    return pd.DataFrame({
        "timestamp": pd.date_range("2025-01-01", periods=n, freq="D"),
        "open": close - np.random.rand(n),
        "high": close + np.abs(np.random.randn(n)),
        "low": close - np.abs(np.random.randn(n)),
        "close": close,
        "volume": np.random.randint(1_000_000, 10_000_000, size=n).astype(float),
    })


class TestComputeIndicators:
    def test_returns_dataframe(self):
        df = _make_ohlcv()
        result = compute_indicators(df)
        assert isinstance(result, pd.DataFrame)

    def test_adds_rsi_column(self):
        df = _make_ohlcv()
        result = compute_indicators(df)
        assert "RSI_14" in result.columns

    def test_adds_macd_columns(self):
        df = _make_ohlcv()
        result = compute_indicators(df)
        assert "MACD_12_26_9" in result.columns
        assert "MACDh_12_26_9" in result.columns

    def test_adds_sma_columns(self):
        df = _make_ohlcv()
        result = compute_indicators(df)
        assert "SMA_20" in result.columns
        assert "SMA_50" in result.columns

    def test_adds_bollinger_bands(self):
        df = _make_ohlcv()
        result = compute_indicators(df)
        bb_cols = [c for c in result.columns if c.startswith("BBU_")]
        assert len(bb_cols) > 0, f"No BBU column found in {list(result.columns)}"
        bb_cols = [c for c in result.columns if c.startswith("BBL_")]
        assert len(bb_cols) > 0, f"No BBL column found in {list(result.columns)}"

    def test_short_dataframe_returns_unchanged(self):
        df = _make_ohlcv(n=10)
        result = compute_indicators(df)
        # Should return df without new indicators since data is too short
        assert len(result) == 10

    def test_empty_dataframe_returns_empty(self):
        df = pd.DataFrame()
        result = compute_indicators(df)
        assert result.empty


class TestGenerateTechnicalScore:
    def test_returns_score_dict(self):
        df = compute_indicators(_make_ohlcv())
        result = generate_technical_score(df)
        assert "score" in result
        assert "signals" in result
        assert "summary" in result

    def test_score_in_valid_range(self):
        df = compute_indicators(_make_ohlcv())
        result = generate_technical_score(df)
        assert -1.0 <= result["score"] <= 1.0

    def test_empty_dataframe_returns_zero(self):
        result = generate_technical_score(pd.DataFrame())
        assert result["score"] == 0.0

    def test_short_dataframe_returns_zero(self):
        result = generate_technical_score(_make_ohlcv(n=10))
        assert result["score"] == 0.0

    def test_summary_matches_score(self):
        df = compute_indicators(_make_ohlcv())
        result = generate_technical_score(df)
        score = result["score"]
        summary = result["summary"]

        if score > 0.6:
            assert "Strong Buy" in summary
        elif score > 0.3:
            assert "Buy" in summary
        elif score > -0.3:
            assert "Hold" in summary
        elif score > -0.6:
            assert "Sell" in summary
        else:
            assert "Strong Sell" in summary
