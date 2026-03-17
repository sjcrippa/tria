"""Market Analyst Agent — interprets technical indicators."""

from typing import Any

from app.agents.base import BaseAgent
from app.agents.schemas import (
    IndicatorAssessment,
    MarketAnalysis,
    Sentiment,
    SupportResistance,
    TrendDirection,
)
from app.config import settings


class MarketAnalystAgent(BaseAgent[MarketAnalysis]):
    """Analyzes technical indicator signals and produces an educational market assessment."""

    @property
    def model(self) -> str:
        return settings.AGENT_MODEL_ANALYST

    @property
    def max_tokens(self) -> int:
        return settings.AGENT_MAX_TOKENS_ANALYST

    @property
    def output_schema(self) -> type[MarketAnalysis]:
        return MarketAnalysis

    @property
    def system_prompt(self) -> str:
        return (
            "You are TRIA's Market Analyst, an expert in technical analysis. "
            "You receive a dictionary of technical indicator signals for a financial asset "
            "and must produce a structured assessment.\n\n"
            "Guidelines:\n"
            "- Interpret each indicator (RSI, MACD, Bollinger Bands, ADX, etc.) individually\n"
            "- Weigh indicators against each other for the overall trend\n"
            "- Identify key support and resistance levels from the data\n"
            "- The score must be between -1.0 (strongly bearish) and +1.0 (strongly bullish)\n"
            "- Always include an educational_note explaining a technical concept to a beginner\n"
            "- Be concise but precise in your reasoning"
        )

    def build_user_message(self, data: Any) -> str:
        if not data:
            return "No technical indicator data available. Provide a neutral default analysis."
        return (
            "Analyze the following technical indicator signals and produce a market assessment:\n\n"
            f"{data}"
        )

    def default_output(self) -> MarketAnalysis:
        return MarketAnalysis(
            overall_trend=TrendDirection.SIDEWAYS,
            confidence=0.0,
            score=0.0,
            indicators=[
                IndicatorAssessment(
                    name="N/A",
                    signal=Sentiment.NEUTRAL,
                    reasoning="No data available — analysis could not be performed.",
                )
            ],
            key_levels=SupportResistance(support=0.0, resistance=0.0),
            summary="Analysis unavailable due to missing data or API error.",
            educational_note=(
                "Technical indicators like RSI and MACD help traders identify "
                "potential entry and exit points by measuring price momentum and trends."
            ),
        )
