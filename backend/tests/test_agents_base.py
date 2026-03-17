"""Tests for BaseAgent with mocked instructor client."""

from unittest.mock import AsyncMock, patch

import pytest
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent
from app.agents.client import reset_client


# ── Test schema & concrete agent ────────────────────────────────────────

class DummyOutput(BaseModel):
    value: str = Field(description="Test value")
    score: float = Field(ge=-1.0, le=1.0)


class DummyAgent(BaseAgent[DummyOutput]):
    @property
    def model(self) -> str:
        return "claude-sonnet-4-6"

    @property
    def max_tokens(self) -> int:
        return 1024

    @property
    def output_schema(self) -> type[DummyOutput]:
        return DummyOutput

    @property
    def system_prompt(self) -> str:
        return "You are a test agent."

    def build_user_message(self, data: dict) -> str:
        return f"Analyze: {data}"

    def default_output(self) -> DummyOutput:
        return DummyOutput(value="default", score=0.0)


# ── Fixtures ────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _reset():
    """Reset the client cache before each test."""
    reset_client()
    yield
    reset_client()


@pytest.fixture
def agent():
    return DummyAgent()


# ── Tests ───────────────────────────────────────────────────────────────

class TestBaseAgentProperties:
    def test_model(self, agent):
        assert agent.model == "claude-sonnet-4-6"

    def test_max_tokens(self, agent):
        assert agent.max_tokens == 1024

    def test_output_schema(self, agent):
        assert agent.output_schema is DummyOutput

    def test_system_prompt(self, agent):
        assert "test agent" in agent.system_prompt

    def test_thinking_config_default_none(self, agent):
        assert agent.thinking_config is None


class TestBaseAgentAnalyze:
    @pytest.fixture
    def mock_client(self):
        client = AsyncMock()
        with patch("app.agents.base.get_llm_client", return_value=client):
            yield client

    async def test_successful_parse(self, agent, mock_client):
        expected = DummyOutput(value="parsed", score=0.5)
        mock_client.create = AsyncMock(return_value=expected)
        result = await agent.analyze({"key": "value"})
        assert result.value == "parsed"
        assert result.score == 0.5

    async def test_error_returns_default(self, agent, mock_client):
        mock_client.create = AsyncMock(side_effect=RuntimeError("boom"))
        result = await agent.analyze({"key": "value"})
        assert result.value == "default"
        assert result.score == 0.0

    async def test_user_message_passed_correctly(self, agent, mock_client):
        expected = DummyOutput(value="test", score=0.0)
        mock_client.create = AsyncMock(return_value=expected)
        await agent.analyze({"test_key": 42})

        call_kwargs = mock_client.create.call_args
        messages = call_kwargs.kwargs.get("messages") or call_kwargs[1].get("messages")
        user_msg = messages[-1]
        assert user_msg["role"] == "user"
        assert "test_key" in user_msg["content"]

    async def test_system_prompt_in_messages(self, agent, mock_client):
        expected = DummyOutput(value="test", score=0.0)
        mock_client.create = AsyncMock(return_value=expected)
        await agent.analyze({"key": "value"})

        call_kwargs = mock_client.create.call_args
        messages = call_kwargs.kwargs.get("messages") or call_kwargs[1].get("messages")
        system_msg = messages[0]
        assert system_msg["role"] == "system"
        assert "test agent" in system_msg["content"]

    async def test_max_retries_passed(self, agent, mock_client):
        expected = DummyOutput(value="test", score=0.0)
        mock_client.create = AsyncMock(return_value=expected)
        await agent.analyze({"key": "value"})

        call_kwargs = mock_client.create.call_args
        max_retries = call_kwargs.kwargs.get("max_retries")
        assert max_retries == 2

    async def test_response_model_passed(self, agent, mock_client):
        expected = DummyOutput(value="test", score=0.0)
        mock_client.create = AsyncMock(return_value=expected)
        await agent.analyze({"key": "value"})

        call_kwargs = mock_client.create.call_args
        response_model = call_kwargs.kwargs.get("response_model")
        assert response_model is DummyOutput
