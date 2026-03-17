"""Tests for agent Pydantic schemas."""

import pytest
from pydantic import ValidationError

from app.agents.schemas import (
    GeopoliticalAnalysis,
    GeopoliticalEvent,
    ImpactLevel,
    IndicatorAssessment,
    MarketAnalysis,
    RiskFactor,
    RiskLevel,
    Sentiment,
    SentimentAnalysis,
    SupportResistance,
    TextSentiment,
    TimeHorizon,
    TradeAction,
    TradingRecommendation,
    TrendDirection,
)


# ── Enum Tests ──────────────────────────────────────────────────────────

class TestEnums:
    def test_sentiment_values(self):
        assert Sentiment.VERY_BEARISH == "very_bearish"
        assert Sentiment.VERY_BULLISH == "very_bullish"
        assert len(Sentiment) == 7

    def test_trend_direction_values(self):
        assert TrendDirection.STRONG_UPTREND == "strong_uptrend"
        assert len(TrendDirection) == 5

    def test_trade_action_values(self):
        assert TradeAction.STRONG_BUY == "strong_buy"
        assert TradeAction.STRONG_SELL == "strong_sell"
        assert len(TradeAction) == 5

    def test_risk_level_values(self):
        assert len(RiskLevel) == 4

    def test_impact_level_values(self):
        assert len(ImpactLevel) == 5

    def test_time_horizon_values(self):
        assert len(TimeHorizon) == 3


# ── MarketAnalysis Tests ────────────────────────────────────────────────

class TestMarketAnalysis:
    @pytest.fixture
    def valid_market_data(self):
        return {
            "overall_trend": "uptrend",
            "confidence": 0.8,
            "score": 0.65,
            "indicators": [
                {"name": "RSI", "signal": "bullish", "reasoning": "RSI at 60"},
            ],
            "key_levels": {"support": 150.0, "resistance": 170.0},
            "summary": "Market is trending up with strong momentum.",
            "educational_note": "RSI measures momentum.",
        }

    def test_valid_market_analysis(self, valid_market_data):
        m = MarketAnalysis(**valid_market_data)
        assert m.overall_trend == TrendDirection.UPTREND
        assert m.confidence == 0.8
        assert m.score == 0.65
        assert len(m.indicators) == 1
        assert m.indicators[0].name == "RSI"

    def test_score_bounds_lower(self, valid_market_data):
        valid_market_data["score"] = -1.5
        with pytest.raises(ValidationError):
            MarketAnalysis(**valid_market_data)

    def test_score_bounds_upper(self, valid_market_data):
        valid_market_data["score"] = 1.5
        with pytest.raises(ValidationError):
            MarketAnalysis(**valid_market_data)

    def test_confidence_bounds(self, valid_market_data):
        valid_market_data["confidence"] = 1.5
        with pytest.raises(ValidationError):
            MarketAnalysis(**valid_market_data)

    def test_invalid_trend(self, valid_market_data):
        valid_market_data["overall_trend"] = "unknown"
        with pytest.raises(ValidationError):
            MarketAnalysis(**valid_market_data)

    def test_educational_note_required(self, valid_market_data):
        del valid_market_data["educational_note"]
        with pytest.raises(ValidationError):
            MarketAnalysis(**valid_market_data)


# ── SentimentAnalysis Tests ─────────────────────────────────────────────

class TestSentimentAnalysis:
    @pytest.fixture
    def valid_sentiment_data(self):
        return {
            "overall_sentiment": "bullish",
            "score": 0.7,
            "key_themes": ["earnings beat", "AI growth"],
            "breakdown": [
                {
                    "text": "Apple beats earnings",
                    "sentiment": "bullish",
                    "score": 0.9,
                    "reasoning": "Positive earnings surprise",
                },
            ],
            "summary": "Overall positive sentiment.",
            "educational_note": "Earnings surprises move prices.",
        }

    def test_valid_sentiment_analysis(self, valid_sentiment_data):
        s = SentimentAnalysis(**valid_sentiment_data)
        assert s.overall_sentiment == Sentiment.BULLISH
        assert s.score == 0.7
        assert len(s.breakdown) == 1

    def test_breakdown_score_bounds(self, valid_sentiment_data):
        valid_sentiment_data["breakdown"][0]["score"] = 2.0
        with pytest.raises(ValidationError):
            SentimentAnalysis(**valid_sentiment_data)

    def test_empty_breakdown_ok(self, valid_sentiment_data):
        valid_sentiment_data["breakdown"] = []
        s = SentimentAnalysis(**valid_sentiment_data)
        assert s.breakdown == []


# ── GeopoliticalAnalysis Tests ──────────────────────────────────────────

class TestGeopoliticalAnalysis:
    @pytest.fixture
    def valid_geo_data(self):
        return {
            "overall_impact": "moderate",
            "market_sentiment": "slightly_bearish",
            "score": -0.3,
            "events": [
                {
                    "event": "Trade tensions escalate",
                    "impact_level": "high",
                    "affected_sectors": ["Technology", "Manufacturing"],
                    "market_effect": "bearish",
                    "reasoning": "Tariffs increase costs",
                },
            ],
            "affected_regions": ["Asia", "North America"],
            "summary": "Trade tensions rising.",
            "educational_note": "Trade wars impact supply chains.",
        }

    def test_valid_geopolitical_analysis(self, valid_geo_data):
        g = GeopoliticalAnalysis(**valid_geo_data)
        assert g.overall_impact == ImpactLevel.MODERATE
        assert g.score == -0.3
        assert len(g.events) == 1

    def test_event_impact_level(self, valid_geo_data):
        valid_geo_data["events"][0]["impact_level"] = "invalid"
        with pytest.raises(ValidationError):
            GeopoliticalAnalysis(**valid_geo_data)


# ── TradingRecommendation Tests ─────────────────────────────────────────

class TestTradingRecommendation:
    @pytest.fixture
    def valid_recommendation(self):
        return {
            "action": "buy",
            "confidence": 0.75,
            "score": 0.6,
            "time_horizon": "medium_term",
            "risk_level": "moderate",
            "risk_factors": [
                {
                    "factor": "Earnings volatility",
                    "severity": "moderate",
                    "mitigation": "Use stop-loss orders",
                },
            ],
            "rationale": "Strong technicals with positive sentiment.",
            "key_drivers": ["RSI momentum", "Positive earnings"],
            "contrarian_view": "Overbought conditions could trigger pullback.",
            "educational_note": "Always use stop-loss orders.",
        }

    def test_valid_recommendation(self, valid_recommendation):
        r = TradingRecommendation(**valid_recommendation)
        assert r.action == TradeAction.BUY
        assert r.confidence == 0.75
        assert r.time_horizon == TimeHorizon.MEDIUM

    def test_all_trade_actions(self, valid_recommendation):
        for action in TradeAction:
            valid_recommendation["action"] = action.value
            r = TradingRecommendation(**valid_recommendation)
            assert r.action == action

    def test_risk_factor_required_fields(self):
        with pytest.raises(ValidationError):
            RiskFactor(factor="test", severity="moderate")  # missing mitigation

    def test_score_at_boundaries(self, valid_recommendation):
        valid_recommendation["score"] = -1.0
        r = TradingRecommendation(**valid_recommendation)
        assert r.score == -1.0

        valid_recommendation["score"] = 1.0
        r = TradingRecommendation(**valid_recommendation)
        assert r.score == 1.0


# ── Nested Model Tests ──────────────────────────────────────────────────

class TestNestedModels:
    def test_indicator_assessment(self):
        ia = IndicatorAssessment(name="RSI", signal="bullish", reasoning="Above 50")
        assert ia.name == "RSI"
        assert ia.signal == Sentiment.BULLISH

    def test_support_resistance(self):
        sr = SupportResistance(support=100.0, resistance=120.0)
        assert sr.support == 100.0
        assert sr.resistance == 120.0

    def test_text_sentiment_score_bounds(self):
        with pytest.raises(ValidationError):
            TextSentiment(text="test", sentiment="neutral", score=1.5, reasoning="test")

    def test_geopolitical_event(self):
        ge = GeopoliticalEvent(
            event="Fed rate hike",
            impact_level="high",
            affected_sectors=["Finance"],
            market_effect="bearish",
            reasoning="Higher rates pressure equities",
        )
        assert ge.impact_level == ImpactLevel.HIGH
        assert ge.market_effect == Sentiment.BEARISH
