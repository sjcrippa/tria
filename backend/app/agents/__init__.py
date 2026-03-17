"""TRIA Claude Agent System.

Four specialized agents for trading analysis:
- MarketAnalystAgent: Technical indicator interpretation
- SentimentAnalystAgent: News headline sentiment
- GeopoliticalAnalystAgent: Global event impact
- SynthesizerAgent: Final recommendation synthesis
"""

from app.agents.geopolitical_analyst import GeopoliticalAnalystAgent
from app.agents.market_analyst import MarketAnalystAgent
from app.agents.schemas import (
    GeopoliticalAnalysis,
    MarketAnalysis,
    SentimentAnalysis,
    TradingRecommendation,
)
from app.agents.sentiment_analyst import SentimentAnalystAgent
from app.agents.synthesizer import SynthesizerAgent

__all__ = [
    "GeopoliticalAnalystAgent",
    "GeopoliticalAnalysis",
    "MarketAnalystAgent",
    "MarketAnalysis",
    "SentimentAnalysis",
    "SentimentAnalystAgent",
    "SynthesizerAgent",
    "TradingRecommendation",
]
