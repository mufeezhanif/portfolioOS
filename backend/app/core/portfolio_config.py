from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class FeatureFlags(BaseModel):
    discord: bool = True
    voice: bool = True
    stats_page: bool = True
    system_page: bool = True
    demo_mode: bool = False


class PortfolioConfig(BaseModel):
    site_name: str = "PortfolioOS"
    domain: str = "localhost"
    accent_color: str = "#3b82f6"
    footer_badge: bool = True
    footer_badge_url: str = "https://github.com/portfolioos/portfolioos"
    ai_fallback_chain: list[str] = Field(default_factory=lambda: ["groq", "gemini", "anthropic"])
    ai_monthly_budget_usd: float = 10.0
    features: FeatureFlags = Field(default_factory=FeatureFlags)


def _config_path() -> Path:
    return Path(__file__).resolve().parents[3] / "portfolio.config.yaml"


@lru_cache
def load_portfolio_config() -> PortfolioConfig:
    path = _config_path()
    if not path.exists():
        return PortfolioConfig()
    with path.open() as f:
        data = yaml.safe_load(f) or {}
    return PortfolioConfig.model_validate(data)
