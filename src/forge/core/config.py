from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # System Info
    PROJECT_NAME: str = "FORGE AI"
    VERSION: str = "0.1.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True

    # Security
    SECRET_KEY: str = "forge-super-secret-key-change-in-production-32bytes!"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours

    # Database
    DATABASE_PROVIDER: Literal["sqlite", "postgres"] = "sqlite"
    DATABASE_URL: str = "sqlite+aiosqlite:///./forge_dev.db"

    # Provider Abstractions
    STORAGE_PROVIDER: Literal["local", "s3"] = "local"
    LOCAL_STORAGE_DIR: str = "./storage_data"
    AWS_S3_BUCKET: str = "forge-artifacts"
    AWS_REGION: str = "us-east-1"

    QUEUE_PROVIDER: Literal["local", "sqs"] = "local"
    REDIS_URL: str = "redis://localhost:6379/0"
    AWS_SQS_QUEUE_URL: str = ""

    MODEL_PROVIDER: Literal["mock", "openai", "anthropic", "bedrock"] = "mock"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    DEFAULT_MODEL_NAME: str = "gpt-4o-mini"

    # Agent Guardrails & Budget Controls
    MAX_RUN_COST_USD: float = Field(default=2.00, description="Max USD budget per autonomous agent run")
    MAX_TOKENS_PER_RUN: int = 100_000
    MAX_AGENT_STEPS: int = 25
    MAX_SANDBOX_TIMEOUT_SECONDS: int = 30

settings = Settings()
