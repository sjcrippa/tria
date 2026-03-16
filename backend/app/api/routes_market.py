"""Market data API routes."""

from fastapi import APIRouter, HTTPException, Query

from app.data.market import (
    fetch_asset_info,
    fetch_finnhub_news,
    fetch_finnhub_quote,
    fetch_ohlcv,
    search_symbols,
)
from app.analysis.technical import compute_indicators, generate_technical_score

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/search")
async def search(q: str = Query(..., min_length=1)):
    """Search for assets by name or symbol."""
    results = search_symbols(q)
    return {"results": results}


@router.get("/{symbol}")
async def get_asset(symbol: str):
    """Get current asset info and price."""
    try:
        info = fetch_asset_info(symbol.upper())
        quote = fetch_finnhub_quote(symbol.upper())
        return {
            "info": info,
            "quote": quote,
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Asset not found: {e}")


@router.get("/{symbol}/history")
async def get_history(
    symbol: str,
    period: str = Query("3mo", pattern="^(1d|5d|1mo|3mo|6mo|1y|2y|5y|max)$"),
    interval: str = Query("1d", pattern="^(1m|5m|15m|1h|1d|1wk|1mo)$"),
):
    """Get historical OHLCV data."""
    df = fetch_ohlcv(symbol.upper(), period=period, interval=interval)
    if df.empty:
        raise HTTPException(status_code=404, detail="No data found")

    records = df.to_dict(orient="records")
    # Convert timestamps to strings
    for r in records:
        if "timestamp" in r:
            r["timestamp"] = str(r["timestamp"])

    return {"symbol": symbol.upper(), "period": period, "interval": interval, "data": records}


@router.get("/{symbol}/analysis")
async def get_technical_analysis(
    symbol: str,
    period: str = Query("6mo", pattern="^(3mo|6mo|1y|2y)$"),
):
    """Get technical analysis with indicators and score."""
    df = fetch_ohlcv(symbol.upper(), period=period, interval="1d")
    if df.empty:
        raise HTTPException(status_code=404, detail="No data found")

    df = compute_indicators(df)
    score = generate_technical_score(df)

    # Return last 5 days of indicator data for the frontend
    recent = df.tail(5).to_dict(orient="records")
    for r in recent:
        if "timestamp" in r:
            r["timestamp"] = str(r["timestamp"])
        # Clean NaN values
        for k, v in list(r.items()):
            if isinstance(v, float) and (v != v):  # NaN check
                r[k] = None

    return {
        "symbol": symbol.upper(),
        "technical_score": score,
        "recent_data": recent,
    }


@router.get("/{symbol}/news")
async def get_asset_news(symbol: str, days: int = Query(7, ge=1, le=30)):
    """Get news for a specific asset."""
    news = fetch_finnhub_news(symbol.upper(), days_back=days)
    return {"symbol": symbol.upper(), "news": news}
