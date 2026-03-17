"""Trading signals API routes.

Phase 2: Uses Claude agent pipeline for analysis when API key is available.
Falls back to heuristic scoring when no key is configured.
"""

import asyncio
import logging

from fastapi import APIRouter, HTTPException, Query

from app.agents.geopolitical_analyst import GeopoliticalAnalystAgent
from app.agents.market_analyst import MarketAnalystAgent
from app.agents.sentiment_analyst import SentimentAnalystAgent
from app.agents.synthesizer import SynthesizerAgent
from app.analysis.fundamental import analyze_fundamentals
from app.analysis.sentiment import basic_sentiment_score
from app.analysis.technical import compute_indicators, generate_technical_score
from app.config import settings
from app.data.geopolitical import fetch_market_relevant_events
from app.data.market import fetch_ohlcv
from app.data.news import fetch_rss_news

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/signals", tags=["signals"])

# Agent singletons (stateless, safe to reuse)
_market_agent = MarketAnalystAgent()
_sentiment_agent = SentimentAnalystAgent()
_geopolitical_agent = GeopoliticalAnalystAgent()
_synthesizer_agent = SynthesizerAgent()


@router.get("/{symbol}")
async def get_signal(symbol: str):
    """Generate a composite trading signal for an asset.

    When ANTHROPIC_API_KEY is set, runs 3 analyst agents in parallel
    then feeds results to the Synthesizer for a final recommendation.
    Falls back to heuristic scoring otherwise.
    """
    symbol = symbol.upper()

    # 1. Technical analysis (always needed)
    df = fetch_ohlcv(symbol, period="6mo", interval="1d")
    if df.empty:
        raise HTTPException(status_code=404, detail="No market data found")

    df = compute_indicators(df)
    technical = generate_technical_score(df)

    # 2. Fundamental analysis
    fundamental = analyze_fundamentals(symbol)

    # 3. Gather raw data for agents
    news = fetch_rss_news(max_per_feed=5)
    headlines = [n["title"] for n in news if n.get("title")]

    # 4. Agent pipeline or heuristic fallback
    use_agents = (
        settings.LLM_PROVIDER in ("ollama", "groq")
        or settings.ANTHROPIC_API_KEY
    )
    if use_agents:
        # Fetch geopolitical events for the geo agent
        try:
            geo_events_raw = fetch_market_relevant_events()
            geo_events = [e.get("title", str(e)) for e in geo_events_raw[:20]]
        except Exception:
            geo_events = []

        # Run 3 analyst agents in parallel
        market_result, sentiment_result, geo_result = await asyncio.gather(
            _market_agent.analyze(technical),
            _sentiment_agent.analyze(headlines[:15]),
            _geopolitical_agent.analyze(geo_events),
        )

        # Feed all analyses to the Synthesizer
        recommendation = await _synthesizer_agent.analyze({
            "symbol": symbol,
            "market": market_result.model_dump_json(),
            "sentiment": sentiment_result.model_dump_json(),
            "geopolitical": geo_result.model_dump_json(),
            "fundamental": str(fundamental),
        })

        # Use agent scores
        t_score = market_result.score
        f_score = fundamental.get("score", 0)
        s_score = sentiment_result.score
        g_score = geo_result.score
    else:
        # Heuristic fallback (no API key)
        scores = [basic_sentiment_score(h) for h in headlines[:20]]
        avg = sum(scores) / len(scores) if scores else 0.0

        t_score = technical.get("score", 0)
        f_score = fundamental.get("score", 0)
        s_score = round(avg, 3)
        g_score = 0.0

        market_result = None
        sentiment_result = None
        geo_result = None
        recommendation = None

    # 5. Composite signal
    composite = (
        settings.WEIGHT_TECHNICAL * t_score
        + settings.WEIGHT_FUNDAMENTAL * f_score
        + settings.WEIGHT_SENTIMENT * s_score
        + settings.WEIGHT_GEOPOLITICAL * g_score
    )
    composite = round(max(-1.0, min(1.0, composite)), 3)

    # Direction & strength
    if composite > 0.3:
        direction = "buy"
    elif composite < -0.3:
        direction = "sell"
    else:
        direction = "hold"

    abs_score = abs(composite)
    if abs_score > 0.6:
        strength = "strong"
    elif abs_score > 0.3:
        strength = "moderate"
    else:
        strength = "weak"

    # Entry/exit based on ATR
    latest_price = float(df.iloc[-1]["close"])
    atr = df.iloc[-1].get("ATRr_14")
    if atr is not None and atr == atr:  # not NaN
        atr = float(atr)
    else:
        atr = latest_price * 0.02

    response = {
        "symbol": symbol,
        "signal": {
            "direction": direction,
            "strength": strength,
            "composite_score": composite,
        },
        "scores": {
            "technical": {
                "score": t_score,
                "weight": settings.WEIGHT_TECHNICAL,
                "detail": technical,
            },
            "fundamental": {
                "score": f_score,
                "weight": settings.WEIGHT_FUNDAMENTAL,
                "detail": fundamental,
            },
            "sentiment": {
                "score": s_score,
                "weight": settings.WEIGHT_SENTIMENT,
                "detail": sentiment_result.model_dump() if sentiment_result else {"summary": "Heuristic fallback"},
            },
            "geopolitical": {
                "score": g_score,
                "weight": settings.WEIGHT_GEOPOLITICAL,
                "detail": geo_result.model_dump() if geo_result else {"summary": "Not available"},
            },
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

    # Add agent recommendation and analyses when available
    if recommendation:
        response["recommendation"] = recommendation.model_dump()
    if market_result:
        response["analyses"] = {
            "market": market_result.model_dump(),
            "sentiment": sentiment_result.model_dump(),
            "geopolitical": geo_result.model_dump(),
        }

    return response


@router.get("/")
async def list_signals(
    symbols: str = Query("AAPL,MSFT,GOOGL,BTC-USD,ETH-USD", description="Comma-separated symbols"),
):
    """Get signals overview for multiple assets."""
    symbol_list = [s.strip().upper() for s in symbols.split(",")]
    results = []

    for symbol in symbol_list[:10]:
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
