from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Core
    DATABASE_URL: str
    JWT_SECRET: str
    ADMIN_PASSWORD_HASH: str
    CORS_ORIGINS: str = "http://localhost:5173"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    SITE_DOMAIN: str = "localhost:5173"
    ANALYTICS_SALT: str = "change-me-analytics-salt"

    # JWT
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # AI
    GROQ_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    AI_FALLBACK_CHAIN: str = "groq,gemini,anthropic"
    AI_MONTHLY_BUDGET_USD: float = 10.0
    DEMO_MODE: bool = False
    GITHUB_TOKEN: str | None = None

    # Discord (optional)
    DISCORD_BOT_TOKEN: str | None = None
    DISCORD_CHANNEL_ID: str | None = None
    DISCORD_DIGEST_HOUR: int = 9

    # Email (optional)
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM: str | None = None

    # Deploy metadata
    DEPLOY_SHA: str = "dev"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def ai_fallback_chain_list(self) -> list[str]:
        return [p.strip() for p in self.AI_FALLBACK_CHAIN.split(",") if p.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
