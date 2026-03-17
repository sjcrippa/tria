"""Tests for SynthesizerAgent."""

from unittest.mock import AsyncMock, patch

import pytest

from app.agents.client import reset_client
from app.agents.schemas import RiskLevel, TimeHorizon, TradeAction, TradingRecommendation
from app.agents.synthesizer import SynthesizerAgent
from app.config import settings


@pytest.fixture(autouse=True)
def _reset():
    reset_client()
    yield
    reset_client()


@pytest.fixture
def agent():
    return SynthesizerAgent()


@pytest.fixture
def sample_data():
    return {
        "symbol": "AAPL",
        "market": "Uptrend, RSI 65, MACD bullish crossover",
        "sentiment": "Bullish, earnings beat expectations",
        "geopolitical": "Low impact, stable environment",
        "fundamental": "P/E 25, strong revenue growth",
    }


class TestSynthesizerProperties:
    def test_model_is_opus(self, agent):
        assert agent.model == settings.AGENT_MODEL_SYNTHESIZER

    def test_max_tokens_large(self, agent):
        assert agent.max_tokens == settings.AGENT_MAX_TOKENS_SYNTHESIZER
        assert agent.max_tokens >= 16000

    def test_output_schema(self, agent):
        assert agent.output_schema is TradingRecommendation

    def test_thinking_config_anthropic(self, agent):
        with patch.object(settings, "LLM_PROVIDER", "anthropic"):
            assert agent.thinking_config is not None
            assert agent.thinking_config["type"] == "enabled"
            assert agent.thinking_config["budget_tokens"] > 0

    def test_thinking_config_non_anthropic_is_none(self, agent):
        with patch.object(settings, "LLM_PROVIDER", "ollama"):
            assert agent.thinking_config is None

    def test_system_prompt_contains_role(self, agent):
        assert "Chief Strategist" in agent.system_prompt

    def test_system_prompt_mentions_educational(self, agent):
        assert "educational_note" in agent.system_prompt

    def test_system_prompt_mentions_beginner(self, agent):
        assert "beginner" in agent.system_prompt


class TestSynthesizerMessages:
    def test_build_user_message_includes_all_sections(self, agent, sample_data):
        msg = agent.build_user_message(sample_data)
        assert "AAPL" in msg
        assert "Market Analysis" in msg
        assert "Sentiment Analysis" in msg
        assert "Geopolitical Analysis" in msg
        assert "Fundamental Data" in msg

    def test_build_user_message_handles_missing_data(self, agent):
        msg = agent.build_user_message({"symbol": "BTC"})
        assert "BTC" in msg
        assert "No market analysis available" in msg

    def test_build_user_message_no_symbol(self, agent):
        msg = agent.build_user_message({})
        assert "UNKNOWN" in msg


class TestSynthesizerDefault:
    def test_default_action_is_hold(self, agent):
        default = agent.default_output()
        assert default.action == TradeAction.HOLD
        assert default.confidence == 0.0
        assert default.score == 0.0
        assert default.risk_level == RiskLevel.HIGH

    def test_default_has_risk_factors(self, agent):
        default = agent.default_output()
        assert len(default.risk_factors) > 0

    def test_default_output_validates(self, agent):
        default = agent.default_output()
        TradingRecommendation.model_validate(default.model_dump())


class TestSynthesizerAnalyze:
    async def test_analyze_with_anthropic_passes_thinking(self, agent, sample_data):
        expected = agent.default_output()
        expected.action = TradeAction.BUY
        expected.score = 0.7
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with (
            patch("app.agents.base.get_llm_client", return_value=mock_client),
            patch.object(settings, "LLM_PROVIDER", "anthropic"),
        ):
            result = await agent.analyze(sample_data)

        assert result.action == TradeAction.BUY
        assert result.score == 0.7

        # Verify thinking was passed for anthropic
        call_kwargs = mock_client.create.call_args
        thinking = call_kwargs.kwargs.get("thinking")
        assert thinking == {"type": "enabled", "budget_tokens": 8000}

    async def test_analyze_with_ollama_no_thinking(self, agent, sample_data):
        expected = agent.default_output()
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with (
            patch("app.agents.base.get_llm_client", return_value=mock_client),
            patch.object(settings, "LLM_PROVIDER", "ollama"),
        ):
            await agent.analyze(sample_data)

        # Verify thinking was NOT passed for ollama
        call_kwargs = mock_client.create.call_args
        assert "thinking" not in call_kwargs.kwargs

    async def test_analyze_error_returns_hold(self, agent, sample_data):
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(side_effect=RuntimeError("fail"))
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze(sample_data)
        assert result.action == TradeAction.HOLD
        assert result.score == 0.0

    async def test_analyze_max_tokens_in_request(self, agent, sample_data):
        expected = agent.default_output()
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            await agent.analyze(sample_data)

        call_kwargs = mock_client.create.call_args
        max_tokens = call_kwargs.kwargs.get("max_tokens")
        assert max_tokens == settings.AGENT_MAX_TOKENS_SYNTHESIZER
