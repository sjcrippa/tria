"""Sentiment Analyst Agent — analyzes news headlines for market sentiment."""

from typing import Any

from app.agents.base import BaseAgent
from app.agents.schemas import Sentiment, SentimentAnalysis
from app.config import settings


class SentimentAnalystAgent(BaseAgent[SentimentAnalysis]):
    """Analyzes news headlines and produces an educational sentiment assessment."""

    @property
    def model(self) -> str:
        return settings.AGENT_MODEL_ANALYST

    @property
    def max_tokens(self) -> int:
        return settings.AGENT_MAX_TOKENS_ANALYST

    @property
    def output_schema(self) -> type[SentimentAnalysis]:
        return SentimentAnalysis

    @property
    def system_prompt(self) -> str:
        return (
            "You are TRIA's Sentiment Analyst, an expert in financial news interpretation. "
            "You receive a list of news headlines and must assess overall market sentiment.\n\n"
            "Guidelines:\n"
            "- Analyze each headline individually in the breakdown\n"
            "- Identify recurring themes across headlines\n"
            "- The score must be between -1.0 (very bearish) and +1.0 (very bullish)\n"
            "- Consider both explicit sentiment and implied sentiment\n"
            "- Always include an educational_note explaining how news affects markets\n"
            "- Be concise but precise in your reasoning"
        )

    def build_user_message(self, data: Any) -> str:
        if not data:
            return "No news headlines available. Provide a neutral default analysis."

        headlines = data if isinstance(data, list) else [data]
        numbered = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(headlines[:15]))
        return (
            "Analyze the sentiment of these financial news headlines:\n\n"
            f"{numbered}"
        )

    def default_output(self) -> SentimentAnalysis:
        return SentimentAnalysis(
            overall_sentiment=Sentiment.NEUTRAL,
            score=0.0,
            key_themes=[],
            breakdown=[],
            summary="Sentiment analysis unavailable due to missing data or API error.",
            educational_note=(
                "News sentiment can move markets quickly. Positive earnings reports, "
                "analyst upgrades, and product launches tend to push prices up, while "
                "negative news can trigger sell-offs."
            ),
        )
