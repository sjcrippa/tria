"""Tests for SentimentAnalystAgent."""

from unittest.mock import AsyncMock, patch

import pytest

from app.agents.client import reset_client
from app.agents.schemas import Sentiment, SentimentAnalysis
from app.agents.sentiment_analyst import SentimentAnalystAgent
from app.config import settings


@pytest.fixture(autouse=True)
def _reset():
    reset_client()
    yield
    reset_client()


@pytest.fixture
def agent():
    return SentimentAnalystAgent()


class TestSentimentAnalystProperties:
    def test_model_is_analyst(self, agent):
        assert agent.model == settings.AGENT_MODEL_ANALYST

    def test_max_tokens(self, agent):
        assert agent.max_tokens == settings.AGENT_MAX_TOKENS_ANALYST

    def test_output_schema(self, agent):
        assert agent.output_schema is SentimentAnalysis

    def test_system_prompt_contains_role(self, agent):
        assert "Sentiment Analyst" in agent.system_prompt

    def test_system_prompt_mentions_educational(self, agent):
        assert "educational_note" in agent.system_prompt


class TestSentimentAnalystMessages:
    def test_build_user_message_with_headlines(self, agent):
        headlines = ["Apple beats earnings", "Fed raises rates"]
        msg = agent.build_user_message(headlines)
        assert "1. Apple beats earnings" in msg
        assert "2. Fed raises rates" in msg

    def test_build_user_message_limits_to_15(self, agent):
        headlines = [f"Headline {i}" for i in range(20)]
        msg = agent.build_user_message(headlines)
        assert "15." in msg
        assert "16." not in msg

    def test_build_user_message_empty_list(self, agent):
        msg = agent.build_user_message([])
        assert "no" in msg.lower() or "neutral" in msg.lower()

    def test_build_user_message_single_string(self, agent):
        msg = agent.build_user_message("Single headline")
        assert "1. Single headline" in msg


class TestSentimentAnalystDefault:
    def test_default_output_is_neutral(self, agent):
        default = agent.default_output()
        assert default.overall_sentiment == Sentiment.NEUTRAL
        assert default.score == 0.0
        assert default.breakdown == []
        assert default.educational_note != ""

    def test_default_output_validates(self, agent):
        default = agent.default_output()
        SentimentAnalysis.model_validate(default.model_dump())


class TestSentimentAnalystAnalyze:
    async def test_analyze_returns_parsed_output(self, agent):
        expected = agent.default_output()
        expected.score = -0.5
        expected.overall_sentiment = Sentiment.BEARISH
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(return_value=expected)
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze(["Bad news everywhere"])
        assert result.score == -0.5
        assert result.overall_sentiment == Sentiment.BEARISH

    async def test_analyze_error_returns_default(self, agent):
        mock_client = AsyncMock()
        mock_client.create = AsyncMock(side_effect=RuntimeError("fail"))
        with patch("app.agents.base.get_llm_client", return_value=mock_client):
            result = await agent.analyze(["Some headline"])
        assert result.score == 0.0
        assert result.overall_sentiment == Sentiment.NEUTRAL
