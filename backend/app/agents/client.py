"""Multi-provider LLM client factory using instructor.

Builds an async instructor client for the configured provider
(ollama, groq, anthropic). Clients are cached by (provider, model)
to avoid recreating on every agent call.
"""

import instructor

from app.config import settings

_cache: dict[tuple[str, str], instructor.AsyncInstructor] = {}


def get_llm_client(model: str) -> instructor.AsyncInstructor:
    """Return a cached async instructor client for the given model.

    The provider is determined by ``settings.LLM_PROVIDER``.
    """
    provider = settings.LLM_PROVIDER
    key = (provider, model)

    if key not in _cache:
        provider_string = f"{provider}/{model}"
        _cache[key] = instructor.from_provider(
            provider_string, async_client=True
        )

    return _cache[key]


def reset_client() -> None:
    """Clear the client cache. Used in tests for isolation."""
    _cache.clear()
