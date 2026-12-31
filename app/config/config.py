"""Application settings loaded from the environment and .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "vietmind_ai"
    google_api_key: str | None = None
    google_search_engine_id: str | None = None
    gpt_oss_url: str | None = None

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
