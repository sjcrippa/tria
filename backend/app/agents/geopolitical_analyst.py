"""Geopolitical Analyst Agent — assesses global event impact on markets."""

from typing import Any

from app.agents.base import BaseAgent
from app.agents.schemas import GeopoliticalAnalysis, ImpactLevel, Sentiment
from app.config import settings


class GeopoliticalAnalystAgent(BaseAgent[GeopoliticalAnalysis]):
    """Analyzes geopolitical events and produces an educational market impact assessment."""

    @property
    def model(self) -> str:
        return settings.AGENT_MODEL_ANALYST

    @property
    def max_tokens(self) -> int:
        return settings.AGENT_MAX_TOKENS_ANALYST

    @property
    def output_schema(self) -> type[GeopoliticalAnalysis]:
        return GeopoliticalAnalysis

    @property
    def system_prompt(self) -> str:
        return (
            "You are TRIA's Geopolitical Analyst, an expert in global affairs and their "
            "impact on financial markets. You receive a list of geopolitical events and must "
            "assess their potential market impact.\n\n"
            "Guidelines:\n"
            "- Evaluate each event's direct and indirect market impact\n"
            "- Consider which sectors and regions are most affected\n"
            "- The score must be between -1.0 (very negative for markets) and +1.0 (very positive)\n"
            "- Distinguish between short-term volatility and long-term structural changes\n"
            "- Always include an educational_note about geopolitics and markets\n"
            "- Be concise but precise in your reasoning"
        )

    def build_user_message(self, data: Any) -> str:
        if not data:
            return "No geopolitical events available. Provide a neutral default analysis."

        events = data if isinstance(data, list) else [data]
        formatted = "\n".join(f"- {e}" for e in events[:20])
        return (
            "Analyze the market impact of these geopolitical events:\n\n"
            f"{formatted}"
        )

    def default_output(self) -> GeopoliticalAnalysis:
        return GeopoliticalAnalysis(
            overall_impact=ImpactLevel.NEGLIGIBLE,
            market_sentiment=Sentiment.NEUTRAL,
            score=0.0,
            events=[],
            affected_regions=[],
            summary="Geopolitical analysis unavailable due to missing data or API error.",
            educational_note=(
                "Geopolitical events like trade wars, sanctions, and conflicts can cause "
                "market volatility. Diversification across regions and sectors helps reduce "
                "exposure to geopolitical risk."
            ),
        )
