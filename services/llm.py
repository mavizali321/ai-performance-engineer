"""Factory for the LLM client shared by all LangGraph agent nodes."""

from functools import lru_cache

from langchain_anthropic import ChatAnthropic

from services.config import get_llm_settings


@lru_cache
def get_llm() -> ChatAnthropic:
    settings = get_llm_settings()
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your .env file before "
            "running an analysis."
        )
    return ChatAnthropic(
        model=settings.anthropic_model,
        api_key=settings.anthropic_api_key,
        temperature=0,
    )
