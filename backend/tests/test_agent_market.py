"""Tests for MarketAnalystAgent."""

from unittest.mock import AsyncMock, patch

import pytest

from app.agents.client import reset_client
from app.agents.market_analyst import MarketAnalystAgent
from app.agents.schemas import MarketAnalysis, TrendDirection
from app.config import settings


@pytest.fixture(autouse=True)
def _reset():
    reset_client()
    yield
    reset_client()


@pytest.fixture
def agent():
    return MarketAnalystAgent()


class TestMarketAnalystProperties:
    def test_model_is_analyst(self, agent):
        assert agent.model == settings.AGENT_MODEL_ANALYST

    def test_max_tokens(self, agent):
        assert agent.max_tokens == settings.AGENT_MAX_TOKENS_ANALYST

    def test_output_schema(self, agent):
        assert agent.output_schema is MarketAnalysis

    def test_system_prompt_contains_role(self, agent):
        assert "Market Analyst" in agent.system_prompt

    def test_system_prompt_mentions_educational(self, agent):
        assert "educational_note" in agent.system_prompt


class TestMarketAnalystMessages:
    def test_build_user_message_with_data(self, agent):
        data = {"RSI": 65, "MACD": "bullish crossover"}
        msg = agent.build_user_message(data)
        assert "RSI" in msg
        assert "MACD" in msg

    def test_build_user_message_empty_data(self, agent):
        msg = agent.build_user_message({})
        assert "neutral" in msg.lower() or "no" in msg.lower()

    def test_build_user_message_none_data(self, agent):
        msg = agent.build_user_message(None)
        assert "neutral" in msg.lower() or "no" in msg.lower()


class TestMarketAnalystDefault:
    def test_default_output_is_neutral(self, agent):
        default = agent.default_output()
        assert default.overall_trend == TrendDirection.SIDEWAYS
        assert default.score == 0.0
        assert default.confidence == 0.0
        assert default.educational_note != ""

    def test_default_output_validates(self, agent):
        default = agent.default_output()
        # Should not raise — it's a valid MarketAnalysis
        MarketAnalysis.model_validate(default.model_dump())


class TestMarketAnalystAnalyze:
    async def test_analyze_returns_parsed_output(self, agent):
        expected = agent.default_output()
        expected.score = 0.7
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze({"RSI": 70})
        assert result.score == 0.7

    async def test_analyze_error_returns_default(self, agent):
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(side_effect=RuntimeError("fail"))
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze({"RSI": 70})
        assert result.score == 0.0
        assert result.overall_trend == TrendDirection.SIDEWAYS
