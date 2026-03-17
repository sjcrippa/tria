"""Synthesizer Agent — combines all analyses into a trading recommendation.

Uses Claude Opus with adaptive thinking for deep reasoning across
multiple analytical dimensions.
"""

from typing import Any

from app.agents.base import BaseAgent
from app.agents.schemas import (
    RiskFactor,
    RiskLevel,
    TimeHorizon,
    TradeAction,
    TradingRecommendation,
)
from app.config import settings


class SynthesizerAgent(BaseAgent[TradingRecommendation]):
    """Synthesizes market, sentiment, geopolitical, and fundamental analyses
    into a final trading recommendation with educational content."""

    @property
    def model(self) -> str:
        return settings.AGENT_MODEL_SYNTHESIZER

    @property
    def max_tokens(self) -> int:
        return settings.AGENT_MAX_TOKENS_SYNTHESIZER

    @property
    def output_schema(self) -> type[TradingRecommendation]:
        return TradingRecommendation

    @property
    def thinking_config(self) -> dict | None:
        if settings.LLM_PROVIDER != "anthropic":
            return None
        return {"type": "enabled", "budget_tokens": 8000}

    @property
    def system_prompt(self) -> str:
        return (
            "You are TRIA's Chief Strategist, the final decision-maker that synthesizes "
            "multiple analyses into a single trading recommendation. You receive:\n"
            "1. Market analysis (technical indicators)\n"
            "2. Sentiment analysis (news headlines)\n"
            "3. Geopolitical analysis (global events)\n"
            "4. Fundamental data (financial metrics)\n\n"
            "Guidelines:\n"
            "- Weigh all inputs — no single analysis should dominate\n"
            "- When analyses conflict, explain the tension and pick the most reliable signal\n"
            "- Be conservative: if unsure, recommend HOLD\n"
            "- Identify concrete risk factors with actionable mitigations\n"
            "- The contrarian_view must present a genuine opposing argument\n"
            "- The score must be between -1.0 (strong sell) and +1.0 (strong buy)\n"
            "- Always include an educational_note that teaches a trading concept\n"
            "- Remember: the user is a beginner trader — be clear and helpful"
        )

    def build_user_message(self, data: Any) -> str:
        market = data.get("market", "No market analysis available")
        sentiment = data.get("sentiment", "No sentiment analysis available")
        geopolitical = data.get("geopolitical", "No geopolitical analysis available")
        fundamental = data.get("fundamental", "No fundamental data available")
        symbol = data.get("symbol", "UNKNOWN")

        return (
            f"Synthesize the following analyses for {symbol} into a trading recommendation:\n\n"
            f"## Market Analysis (Technical)\n{market}\n\n"
            f"## Sentiment Analysis (News)\n{sentiment}\n\n"
            f"## Geopolitical Analysis\n{geopolitical}\n\n"
            f"## Fundamental Data\n{fundamental}"
        )

    def default_output(self) -> TradingRecommendation:
        return TradingRecommendation(
            action=TradeAction.HOLD,
            confidence=0.0,
            score=0.0,
            time_horizon=TimeHorizon.MEDIUM,
            risk_level=RiskLevel.HIGH,
            risk_factors=[
                RiskFactor(
                    factor="Analysis unavailable",
                    severity=RiskLevel.HIGH,
                    mitigation="Wait for full analysis before trading.",
                )
            ],
            rationale="Unable to produce a recommendation due to missing data or API error.",
            key_drivers=["Insufficient data"],
            contrarian_view="Without analysis data, any position carries elevated risk.",
            educational_note=(
                "Never trade without a complete analysis. Professional traders always "
                "wait for confirmation from multiple indicators before entering a position."
            ),
        )
