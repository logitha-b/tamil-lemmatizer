"""Application configuration using Pydantic v2 settings."""
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "AETLN"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://aetln:aetln@localhost:5432/aetln",
        alias="DATABASE_URL",
    )
    db_pool_size: int = 20
    db_max_overflow: int = 10
    db_pool_timeout: int = 30

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    redis_ttl: int = 3600

    # JWT
    secret_key: str = Field(default="change-me-in-production-use-256bit-key", alias="SECRET_KEY")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # NLP
    resources_dir: str = "data/resources"
    dictionary_dir: str = "data/dictionary"
    corpus_dir: str = "data/corpus"

    # Engine weights — dictionary verification is the strongest signal
    weight_dictionary: float = 0.45
    weight_grammar: float = 0.15
    weight_rule: float = 0.20
    weight_context: float = 0.05
    weight_corpus: float = 0.05
    weight_transformation: float = 0.05
    weight_reverse: float = 0.03
    weight_memory: float = 0.02

    # Rule evolution
    rule_promotion_threshold: float = 0.75
    rule_retirement_threshold: float = 0.20
    min_rule_observations: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()
