"""Tests for GeopoliticalAnalystAgent."""

from unittest.mock import AsyncMock, patch

import pytest

from app.agents.client import reset_client
from app.agents.geopolitical_analyst import GeopoliticalAnalystAgent
from app.agents.schemas import GeopoliticalAnalysis, ImpactLevel, Sentiment
from app.config import settings


@pytest.fixture(autouse=True)
def _reset():
    reset_client()
    yield
    reset_client()


@pytest.fixture
def agent():
    return GeopoliticalAnalystAgent()


class TestGeopoliticalAnalystProperties:
    def test_model_is_analyst(self, agent):
        assert agent.model == settings.AGENT_MODEL_ANALYST

    def test_max_tokens(self, agent):
        assert agent.max_tokens == settings.AGENT_MAX_TOKENS_ANALYST

    def test_output_schema(self, agent):
        assert agent.output_schema is GeopoliticalAnalysis

    def test_system_prompt_contains_role(self, agent):
        assert "Geopolitical Analyst" in agent.system_prompt

    def test_system_prompt_mentions_educational(self, agent):
        assert "educational_note" in agent.system_prompt


class TestGeopoliticalAnalystMessages:
    def test_build_user_message_with_events(self, agent):
        events = ["US-China trade tensions", "OPEC output cut"]
        msg = agent.build_user_message(events)
        assert "US-China trade tensions" in msg
        assert "OPEC output cut" in msg

    def test_build_user_message_limits_to_20(self, agent):
        events = [f"Event {i}" for i in range(25)]
        msg = agent.build_user_message(events)
        assert "Event 19" in msg
        assert "Event 20" not in msg

    def test_build_user_message_empty_list(self, agent):
        msg = agent.build_user_message([])
        assert "no" in msg.lower() or "neutral" in msg.lower()

    def test_build_user_message_single_string(self, agent):
        msg = agent.build_user_message("Single event")
        assert "Single event" in msg


class TestGeopoliticalAnalystDefault:
    def test_default_output_is_neutral(self, agent):
        default = agent.default_output()
        assert default.overall_impact == ImpactLevel.NEGLIGIBLE
        assert default.market_sentiment == Sentiment.NEUTRAL
        assert default.score == 0.0
        assert default.events == []
        assert default.educational_note != ""

    def test_default_output_validates(self, agent):
        default = agent.default_output()
        GeopoliticalAnalysis.model_validate(default.model_dump())


class TestGeopoliticalAnalystAnalyze:
    async def test_analyze_returns_parsed_output(self, agent):
        expected = agent.default_output()
        expected.score = -0.6
        expected.overall_impact = ImpactLevel.HIGH
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze(["War escalates"])
        assert result.score == -0.6
        assert result.overall_impact == ImpactLevel.HIGH

    async def test_analyze_error_returns_default(self, agent):
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(side_effect=RuntimeError("fail"))
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze(["Some event"])
        assert result.score == 0.0
        assert result.overall_impact == ImpactLevel.NEGLIGIBLE
