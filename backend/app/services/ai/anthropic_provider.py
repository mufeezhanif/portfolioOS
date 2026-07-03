import time

import anthropic

from app.core.config import get_settings
from app.services.ai.types import CompletionResult

settings = get_settings()

MODELS = {"fast": "claude-haiku-4-5-20251001", "smart": "claude-sonnet-4-5-20250929"}


class AnthropicProvider:
    name = "anthropic"

    def __init__(self) -> None:
        self.api_key = settings.ANTHROPIC_API_KEY
        self._client = anthropic.AsyncAnthropic(api_key=self.api_key) if self.api_key else None

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    async def complete(
        self,
        messages: list[dict],
        *,
        model_tier: str = "fast",
        max_tokens: int = 1024,
        json_schema: dict | None = None,
        stream: bool = False,
    ) -> CompletionResult:
        if not self._client:
            raise RuntimeError("Anthropic API key not configured")
        model = MODELS.get(model_tier, MODELS["fast"])
        system = next((m["content"] for m in messages if m["role"] == "system"), None)
        msgs = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"]
        start = time.monotonic()
        response = await self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system or anthropic.NOT_GIVEN,
            messages=msgs,
        )
        latency = int((time.monotonic() - start) * 1000)
        content = response.content[0].text if response.content else ""
        return CompletionResult(
            content=content,
            provider="anthropic",
            model=model,
            tokens_in=response.usage.input_tokens,
            tokens_out=response.usage.output_tokens,
            latency_ms=latency,
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("Anthropic does not provide embeddings")
