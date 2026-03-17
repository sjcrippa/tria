"""Pydantic output schemas for TRIA Claude agents.

Every model includes an educational_note field so the system teaches
the user about trading concepts alongside its analysis.
"""

from enum import Enum
from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────

class Sentiment(str, Enum):
    VERY_BEARISH = "very_bearish"
    BEARISH = "bearish"
    SLIGHTLY_BEARISH = "slightly_bearish"
    NEUTRAL = "neutral"
    SLIGHTLY_BULLISH = "slightly_bullish"
    BULLISH = "bullish"
    VERY_BULLISH = "very_bullish"


class TrendDirection(str, Enum):
    STRONG_UPTREND = "strong_uptrend"
    UPTREND = "uptrend"
    SIDEWAYS = "sideways"
    DOWNTREND = "downtrend"
    STRONG_DOWNTREND = "strong_downtrend"


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"


class TradeAction(str, Enum):
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


class ImpactLevel(str, Enum):
    NEGLIGIBLE = "negligible"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class TimeHorizon(str, Enum):
    SHORT = "short_term"
    MEDIUM = "medium_term"
    LONG = "long_term"


# ── Nested Models ──────────────────────────────────────────────────────

class IndicatorAssessment(BaseModel):
    """Assessment of a single technical indicator."""
    name: str = Field(description="Indicator name (e.g., RSI, MACD)")
    signal: Sentiment = Field(description="Signal direction")
    reasoning: str = Field(description="Why this indicator suggests this direction")


class SupportResistance(BaseModel):
    """Key price levels."""
    support: float = Field(description="Nearest support level")
    resistance: float = Field(description="Nearest resistance level")


class TextSentiment(BaseModel):
    """Sentiment analysis of an individual text."""
    text: str = Field(description="The headline or text analyzed")
    sentiment: Sentiment
    score: float = Field(ge=-1.0, le=1.0, description="Sentiment score")
    reasoning: str = Field(description="Why this sentiment was assigned")


class GeopoliticalEvent(BaseModel):
    """Assessment of a single geopolitical event."""
    event: str = Field(description="Brief event description")
    impact_level: ImpactLevel
    affected_sectors: list[str] = Field(description="Market sectors impacted")
    market_effect: Sentiment = Field(description="Expected market effect")
    reasoning: str


class RiskFactor(BaseModel):
    """A risk factor to consider."""
    factor: str = Field(description="Description of the risk")
    severity: RiskLevel
    mitigation: str = Field(description="How to mitigate this risk")


# ── Agent Output Schemas ───────────────────────────────────────────────

class MarketAnalysis(BaseModel):
    """Output of MarketAnalystAgent: technical indicator assessment."""
    overall_trend: TrendDirection
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in the analysis")
    score: float = Field(ge=-1.0, le=1.0, description="Overall market score")
    indicators: list[IndicatorAssessment] = Field(description="Per-indicator breakdown")
    key_levels: SupportResistance
    summary: str = Field(description="2-3 sentence market summary")
    educational_note: str = Field(
        description="Explanation of a trading concept relevant to this analysis, "
        "aimed at a beginner trader"
    )


class SentimentAnalysis(BaseModel):
    """Output of SentimentAnalystAgent: news headline analysis."""
    overall_sentiment: Sentiment
    score: float = Field(ge=-1.0, le=1.0, description="Overall sentiment score")
    key_themes: list[str] = Field(description="Main themes across all texts")
    breakdown: list[TextSentiment] = Field(description="Per-headline sentiment")
    summary: str = Field(description="2-3 sentence sentiment summary")
    educational_note: str = Field(
        description="Explanation of how news sentiment affects market prices, "
        "aimed at a beginner trader"
    )


class GeopoliticalAnalysis(BaseModel):
    """Output of GeopoliticalAnalystAgent: global event impact assessment."""
    overall_impact: ImpactLevel
    market_sentiment: Sentiment
    score: float = Field(ge=-1.0, le=1.0, description="Overall geopolitical score")
    events: list[GeopoliticalEvent] = Field(description="Per-event analysis")
    affected_regions: list[str] = Field(description="Geographic regions affected")
    summary: str = Field(description="2-3 sentence geopolitical summary")
    educational_note: str = Field(
        description="Explanation of how geopolitical events impact financial markets, "
        "aimed at a beginner trader"
    )


class TradingRecommendation(BaseModel):
    """Output of SynthesizerAgent: final trading recommendation."""
    action: TradeAction
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in recommendation")
    score: float = Field(ge=-1.0, le=1.0, description="Composite score")
    time_horizon: TimeHorizon
    risk_level: RiskLevel
    risk_factors: list[RiskFactor] = Field(description="Key risks to monitor")
    rationale: str = Field(description="Detailed explanation of the recommendation")
    key_drivers: list[str] = Field(description="Top 3-5 factors driving this recommendation")
    contrarian_view: str = Field(
        description="What could go wrong / the opposing perspective"
    )
    educational_note: str = Field(
        description="Explanation of a trading concept relevant to this recommendation, "
        "aimed at a beginner trader"
    )
