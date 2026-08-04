"""Configuration for the shared LLM service layer.

Kept independent from backend/app/core/config.py so that `agents` and
`services` can be reused by non-FastAPI callers (e.g. a worker or CLI)
without importing the backend package.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5"


@lru_cache
def get_llm_settings() -> LLMSettings:
    return LLMSettings()
