"""Sentiment analysis using Claude API and basic heuristics."""

from anthropic import Anthropic
from app.config import settings


async def analyze_sentiment_claude(
    texts: list[str],
    context: str = "financial markets",
) -> dict:
    """Use Claude to analyze sentiment of financial texts.

    Args:
        texts: List of news headlines/summaries to analyze
        context: Context for the analysis

    Returns:
        dict with score (-1 to +1), analysis, and per-text breakdown
    """
    if not settings.ANTHROPIC_API_KEY or not texts:
        return {"score": 0.0, "analysis": "No API key or no texts to analyze", "breakdown": []}

    client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    # Prepare text batch (limit to avoid excessive token usage)
    batch = texts[:15]
    numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(batch))

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Analyze the financial market sentiment of these headlines/texts.
Context: {context}

Texts:
{numbered}

Respond in this exact JSON format (no markdown, just JSON):
{{
    "overall_score": <float from -1.0 (very bearish) to +1.0 (very bullish)>,
    "overall_sentiment": "<bearish|slightly_bearish|neutral|slightly_bullish|bullish>",
    "summary": "<2-3 sentence summary of the overall market mood>",
    "key_themes": ["<theme1>", "<theme2>", "<theme3>"],
    "breakdown": [
        {{"text_index": 1, "sentiment": "<bearish|neutral|bullish>", "score": <float>}},
        ...
    ]
}}""",
            }
        ],
    )

    # Parse Claude's response
    import json

    try:
        response_text = message.content[0].text
        # Try to extract JSON from response
        if "```" in response_text:
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]

        result = json.loads(response_text.strip())
        return {
            "score": float(result.get("overall_score", 0)),
            "sentiment": result.get("overall_sentiment", "neutral"),
            "summary": result.get("summary", ""),
            "key_themes": result.get("key_themes", []),
            "breakdown": result.get("breakdown", []),
            "texts_analyzed": len(batch),
        }
    except (json.JSONDecodeError, IndexError, KeyError):
        return {
            "score": 0.0,
            "analysis": "Failed to parse Claude response",
            "raw_response": message.content[0].text[:500],
            "breakdown": [],
        }


def basic_sentiment_score(title: str) -> float:
    """Quick heuristic sentiment score without LLM (fallback).

    Returns float from -1.0 to +1.0.
    """
    title_lower = title.lower()

    bullish_words = [
        "surge", "rally", "gain", "jump", "soar", "rise", "bull", "boom",
        "record high", "all-time high", "breakout", "upgrade", "beat",
        "optimism", "growth", "strong", "profit",
    ]
    bearish_words = [
        "crash", "plunge", "drop", "fall", "sink", "bear", "bust",
        "record low", "selloff", "sell-off", "downgrade", "miss",
        "fear", "recession", "weak", "loss", "decline", "crisis",
        "default", "bankruptcy",
    ]

    bull_count = sum(1 for w in bullish_words if w in title_lower)
    bear_count = sum(1 for w in bearish_words if w in title_lower)

    total = bull_count + bear_count
    if total == 0:
        return 0.0

    return round((bull_count - bear_count) / total, 2)
