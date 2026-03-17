"""Abstract base agent for all TRIA LLM agents.

All LLM interaction logic lives here — concrete agents only define
domain-specific content (prompts, schemas, message building).
Supports multiple providers (ollama, groq, anthropic) via instructor.
"""

import logging
from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

from app.agents.client import get_llm_client
from app.config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class BaseAgent(ABC, Generic[T]):
    """Base class for all TRIA LLM agents.

    Subclasses must implement all abstract properties/methods.
    The ``analyze`` method handles the full API call lifecycle:
    prompt construction, API call with structured output, error recovery.
    """

    # ── Abstract interface ─────────────────────────────────────────────

    @property
    @abstractmethod
    def model(self) -> str:
        """LLM model ID to use."""

    @property
    @abstractmethod
    def max_tokens(self) -> int:
        """Maximum tokens for the response."""

    @property
    @abstractmethod
    def output_schema(self) -> type[T]:
        """Pydantic model class for structured output."""

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System prompt that defines the agent's role."""

    @abstractmethod
    def build_user_message(self, data: Any) -> str:
        """Build the user message from input data."""

    @abstractmethod
    def default_output(self) -> T:
        """Return a safe default when the API call fails."""

    # ── Concrete implementation ────────────────────────────────────────

    @property
    def thinking_config(self) -> dict | None:
        """Override in subclasses that need extended thinking (e.g., Synthesizer)."""
        return None

    async def analyze(self, data: Any) -> T:
        """Run the agent: build prompt → call API → return structured output.

        On failure, logs the error and returns ``default_output()`` so
        the pipeline never crashes.
        """
        client = get_llm_client(self.model)
        user_message = self.build_user_message(data)

        kwargs: dict[str, Any] = {
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message},
            ],
            "max_retries": 2,
        }

        if settings.LLM_PROVIDER == "anthropic" and self.thinking_config is not None:
            kwargs["thinking"] = self.thinking_config

        try:
            return await client.create(
                response_model=self.output_schema,
                **kwargs,
            )

        except Exception as exc:
            logger.error("%s: error – %s", self.__class__.__name__, exc)
            return self.default_output()
