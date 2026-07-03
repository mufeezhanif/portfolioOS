import asyncio
from functools import lru_cache

import httpx

from app.core.config import get_settings
from app.core.portfolio_config import load_portfolio_config
from app.services.ai.anthropic_provider import AnthropicProvider
from app.services.ai.gemini_provider import GeminiProvider
from app.services.ai.groq_provider import GroqProvider
from app.services.ai.mock_provider import MockProvider
from app.services.ai.types import AIUnavailableError, CompletionResult

settings = get_settings()


class LLMRouter:
    def __init__(self) -> None:
        self._providers = {
            "groq": GroqProvider(),
            "gemini": GeminiProvider(),
            "anthropic": AnthropicProvider(),
            "mock": MockProvider(),
        }
        config = load_portfolio_config()
        chain = config.ai_fallback_chain if not settings.DEMO_MODE else ["mock"]
        self.chain = chain

    def _ordered_providers(self) -> list:
        if settings.DEMO_MODE:
            return [self._providers["mock"]]
        return [self._providers[name] for name in self.chain if name in self._providers]

    async def complete(
        self,
        messages: list[dict],
        *,
        feature: str = "unknown",
        model_tier: str = "fast",
        max_tokens: int = 1024,
        json_schema: dict | None = None,
    ) -> CompletionResult:
        last_error: Exception | None = None
        fallback_from: str | None = None
        for provider in self._ordered_providers():
            if hasattr(provider, "available") and not provider.available:
                continue
            try:
                result = await provider.complete(
                    messages, model_tier=model_tier, max_tokens=max_tokens, json_schema=json_schema
                )
                result.fallback_from = fallback_from
                return result
            except (httpx.HTTPStatusError, httpx.TimeoutException, RuntimeError) as e:
                last_error = e
                fallback_from = provider.name
                continue
        raise AIUnavailableError(str(last_error) if last_error else "All providers unavailable")

    async def embed(self, texts: list[str], *, retries: int = 3) -> list[list[float]]:
        provider = self._providers["mock"] if settings.DEMO_MODE else self._providers["gemini"]
        for attempt in range(retries):
            try:
                return await provider.embed(texts)
            except Exception:
                if attempt == retries - 1:
                    raise
                await asyncio.sleep(2**attempt)
        raise RuntimeError("Embedding failed")

    async def transcribe(self, audio: bytes) -> str:
        if settings.DEMO_MODE:
            return await self._providers["mock"].transcribe(audio)
        return await self._providers["groq"].transcribe(audio)


@lru_cache
def get_llm_router() -> LLMRouter:
    return LLMRouter()
