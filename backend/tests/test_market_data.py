"""Tests for market data ingestion."""

import pandas as pd
from app.data.market import fetch_ohlcv, _detect_asset_type


class TestFetchOhlcv:
    def test_returns_dataframe(self):
        df = fetch_ohlcv("AAPL", period="5d", interval="1d")
        assert isinstance(df, pd.DataFrame)

    def test_has_required_columns(self):
        df = fetch_ohlcv("AAPL", period="5d", interval="1d")
        if not df.empty:
            for col in ["timestamp", "open", "high", "low", "close"]:
                assert col in df.columns

    def test_invalid_symbol_returns_empty(self):
        df = fetch_ohlcv("ZZZZZZNOTREAL123", period="5d", interval="1d")
        assert df.empty


class TestDetectAssetType:
    def test_crypto(self):
        assert _detect_asset_type("BTC-USD", {"quoteType": "CRYPTOCURRENCY"}) == "crypto"

    def test_etf(self):
        assert _detect_asset_type("SPY", {"quoteType": "ETF"}) == "etf"

    def test_forex(self):
        assert _detect_asset_type("EURUSD=X", {"quoteType": "CURRENCY"}) == "forex"

    def test_stock_default(self):
        assert _detect_asset_type("AAPL", {"quoteType": "EQUITY"}) == "stock"

    def test_forex_by_symbol_pattern(self):
        assert _detect_asset_type("GBPUSD=X", {}) == "forex"
