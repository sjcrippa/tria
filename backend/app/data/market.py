"""Market data ingestion from yfinance and Finnhub."""

import yfinance as yf
import finnhub
import pandas as pd
from datetime import datetime, timedelta
from app.config import settings


def get_yfinance_client(symbol: str) -> yf.Ticker:
    return yf.Ticker(symbol)


def fetch_ohlcv(
    symbol: str,
    period: str = "3mo",
    interval: str = "1d",
) -> pd.DataFrame:
    """Fetch OHLCV data from yfinance.

    Args:
        symbol: Ticker symbol (e.g., 'AAPL', 'BTC-USD', 'EURUSD=X')
        period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)
        interval: Data interval (1m, 5m, 15m, 1h, 1d, 1wk, 1mo)
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval)

    if df.empty:
        return pd.DataFrame()

    df = df.reset_index()
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]

    # Normalize column names
    rename_map = {}
    if "date" in df.columns:
        rename_map["date"] = "timestamp"
    if "datetime" in df.columns:
        rename_map["datetime"] = "timestamp"
    if rename_map:
        df = df.rename(columns=rename_map)

    # Keep only OHLCV columns
    keep_cols = ["timestamp", "open", "high", "low", "close", "volume"]
    df = df[[c for c in keep_cols if c in df.columns]]

    return df


def fetch_asset_info(symbol: str) -> dict:
    """Fetch basic asset info from yfinance."""
    ticker = yf.Ticker(symbol)
    info = ticker.info
    return {
        "symbol": symbol,
        "name": info.get("longName") or info.get("shortName", symbol),
        "asset_type": _detect_asset_type(symbol, info),
        "exchange": info.get("exchange", ""),
        "currency": info.get("currency", "USD"),
        "current_price": info.get("regularMarketPrice")
        or info.get("currentPrice"),
        "market_cap": info.get("marketCap"),
        "sector": info.get("sector"),
    }


def fetch_finnhub_quote(symbol: str) -> dict | None:
    """Fetch real-time quote from Finnhub (requires API key)."""
    if not settings.FINNHUB_API_KEY:
        return None

    client = finnhub.Client(api_key=settings.FINNHUB_API_KEY)
    quote = client.quote(symbol)

    if not quote or quote.get("c", 0) == 0:
        return None

    return {
        "current_price": quote["c"],
        "change": quote["d"],
        "change_percent": quote["dp"],
        "high": quote["h"],
        "low": quote["l"],
        "open": quote["o"],
        "previous_close": quote["pc"],
        "timestamp": datetime.fromtimestamp(quote["t"]),
    }


def fetch_finnhub_news(
    symbol: str, days_back: int = 7
) -> list[dict]:
    """Fetch company news from Finnhub."""
    if not settings.FINNHUB_API_KEY:
        return []

    client = finnhub.Client(api_key=settings.FINNHUB_API_KEY)
    today = datetime.now()
    from_date = (today - timedelta(days=days_back)).strftime("%Y-%m-%d")
    to_date = today.strftime("%Y-%m-%d")

    news = client.company_news(symbol, _from=from_date, to=to_date)
    return [
        {
            "source": item.get("source", ""),
            "title": item.get("headline", ""),
            "url": item.get("url", ""),
            "summary": item.get("summary", ""),
            "published_at": datetime.fromtimestamp(item["datetime"])
            if item.get("datetime")
            else None,
        }
        for item in (news or [])
    ]


def search_symbols(query: str) -> list[dict]:
    """Search for symbols matching a query."""
    if settings.FINNHUB_API_KEY:
        client = finnhub.Client(api_key=settings.FINNHUB_API_KEY)
        results = client.symbol_lookup(query)
        return [
            {
                "symbol": r["symbol"],
                "name": r.get("description", ""),
                "type": r.get("type", ""),
            }
            for r in (results.get("result", []) or [])[:10]
        ]

    # Fallback: yfinance search
    ticker = yf.Ticker(query)
    info = ticker.info
    if info.get("symbol"):
        return [{"symbol": info["symbol"], "name": info.get("longName", ""), "type": ""}]
    return []


def _detect_asset_type(symbol: str, info: dict) -> str:
    """Detect asset type from symbol pattern and info."""
    qtype = info.get("quoteType", "").lower()
    if qtype == "cryptocurrency":
        return "crypto"
    if qtype == "etf":
        return "etf"
    if "=x" in symbol.lower() or qtype == "currency":
        return "forex"
    return "stock"
