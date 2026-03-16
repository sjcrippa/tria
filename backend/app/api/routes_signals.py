"""Trading signals API routes."""

from fastapi import APIRouter, HTTPException, Query

from app.data.market import fetch_ohlcv
from app.data.news import fetch_rss_news
from app.analysis.technical import compute_indicators, generate_technical_score
from app.analysis.fundamental import analyze_fundamentals
from app.analysis.sentiment import analyze_sentiment_claude, basic_sentiment_score
from app.config import settings

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("/{symbol}")
async def get_signal(symbol: str):
    """Generate a composite trading signal for an asset.

    Combines technical, fundamental, and sentiment analysis.
    """
    symbol = symbol.upper()

    # 1. Technical analysis
    df = fetch_ohlcv(symbol, period="6mo", interval="1d")
    if df.empty:
        raise HTTPException(status_code=404, detail="No market data found")

    df = compute_indicators(df)
    technical = generate_technical_score(df)

    # 2. Fundamental analysis
    fundamental = analyze_fundamentals(symbol)

    # 3. Sentiment analysis (news headlines)
    news = fetch_rss_news(max_per_feed=5)
    headlines = [n["title"] for n in news if n.get("title")]

    if settings.ANTHROPIC_API_KEY and headlines:
        sentiment = await analyze_sentiment_claude(
            headlines[:10],
            context=f"financial markets, specifically regarding {symbol}",
        )
    else:
        # Fallback to basic heuristic
        scores = [basic_sentiment_score(h) for h in headlines[:20]]
        avg = sum(scores) / len(scores) if scores else 0.0
        sentiment = {"score": round(avg, 3), "summary": "Basic heuristic analysis (no API key)"}

    # 4. Composite signal
    t_score = technical.get("score", 0)
    f_score = fundamental.get("score", 0)
    s_score = sentiment.get("score", 0)
    g_score = 0.0  # Geopolitical (will be added in Phase 2)

    composite = (
        settings.WEIGHT_TECHNICAL * t_score
        + settings.WEIGHT_FUNDAMENTAL * f_score
        + settings.WEIGHT_SENTIMENT * s_score
        + settings.WEIGHT_GEOPOLITICAL * g_score
    )
    composite = round(max(-1.0, min(1.0, composite)), 3)

    # Direction
    if composite > 0.3:
        direction = "buy"
    elif composite < -0.3:
        direction = "sell"
    else:
        direction = "hold"

    # Strength label
    abs_score = abs(composite)
    if abs_score > 0.6:
        strength = "strong"
    elif abs_score > 0.3:
        strength = "moderate"
    else:
        strength = "weak"

    # Latest price for entry/exit suggestions
    latest_price = float(df.iloc[-1]["close"])
    atr = df.iloc[-1].get("ATRr_14")
    if atr is not None and atr == atr:  # not NaN
        atr = float(atr)
    else:
        atr = latest_price * 0.02  # fallback: 2% of price

    return {
        "symbol": symbol,
        "signal": {
            "direction": direction,
            "strength": strength,
            "composite_score": composite,
        },
        "scores": {
            "technical": {"score": t_score, "weight": settings.WEIGHT_TECHNICAL, "detail": technical},
            "fundamental": {"score": f_score, "weight": settings.WEIGHT_FUNDAMENTAL, "detail": fundamental},
            "sentiment": {"score": s_score, "weight": settings.WEIGHT_SENTIMENT, "detail": sentiment},
            "geopolitical": {"score": g_score, "weight": settings.WEIGHT_GEOPOLITICAL, "detail": "Not yet implemented"},
        },
        "trade_suggestion": {
            "entry_price": latest_price,
            "stop_loss": round(latest_price - (2 * atr), 2) if direction == "buy" else round(latest_price + (2 * atr), 2),
            "take_profit": round(latest_price + (3 * atr), 2) if direction == "buy" else round(latest_price - (3 * atr), 2),
            "risk_reward_ratio": 1.5,
            "note": "Stop-loss at 2x ATR, Take-profit at 3x ATR (1:1.5 risk/reward)",
        },
        "disclaimer": "This is not financial advice. Always do your own research.",
    }


@router.get("/")
async def list_signals(
    symbols: str = Query("AAPL,MSFT,GOOGL,BTC-USD,ETH-USD", description="Comma-separated symbols"),
):
    """Get signals overview for multiple assets."""
    symbol_list = [s.strip().upper() for s in symbols.split(",")]
    results = []

    for symbol in symbol_list[:10]:  # Limit to 10 to avoid rate limits
        try:
            df = fetch_ohlcv(symbol, period="6mo", interval="1d")
            if df.empty:
                continue

            df = compute_indicators(df)
            technical = generate_technical_score(df)
            latest_price = float(df.iloc[-1]["close"])
            prev_price = float(df.iloc[-2]["close"]) if len(df) > 1 else latest_price
            change_pct = round(((latest_price - prev_price) / prev_price) * 100, 2)

            results.append({
                "symbol": symbol,
                "price": latest_price,
                "change_percent": change_pct,
                "technical_score": technical["score"],
                "summary": technical["summary"],
            })
        except Exception:
            continue

    return {"signals": results}
