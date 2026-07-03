import time

from google import genai
from google.genai import types

from app.core.config import get_settings
from app.services.ai.types import CompletionResult

settings = get_settings()

MODELS = {"fast": "gemini-2.5-flash", "smart": "gemini-2.5-pro"}
EMBED_MODEL = "gemini-embedding-001"


class GeminiProvider:
    name = "gemini"

    def __init__(self) -> None:
        self.api_key = settings.GEMINI_API_KEY
        self._client = genai.Client(api_key=self.api_key) if self.api_key else None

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
            raise RuntimeError("Gemini API key not configured")
        model = MODELS.get(model_tier, MODELS["fast"])
        contents = [
            types.Content(role="user" if m["role"] == "user" else "model", parts=[types.Part(text=m["content"])])
            for m in messages
            if m["role"] in ("user", "assistant")
        ]
        start = time.monotonic()
        config = types.GenerateContentConfig(max_output_tokens=max_tokens)
        if json_schema:
            config.response_mime_type = "application/json"
        response = await self._client.aio.models.generate_content(
            model=model, contents=contents, config=config
        )
        latency = int((time.monotonic() - start) * 1000)
        return CompletionResult(
            content=response.text or "",
            provider="gemini",
            model=model,
            tokens_in=response.usage_metadata.prompt_token_count if response.usage_metadata else 0,
            tokens_out=response.usage_metadata.candidates_token_count if response.usage_metadata else 0,
            latency_ms=latency,
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not self._client:
            raise RuntimeError("Gemini API key not configured")
        result = await self._client.aio.models.embed_content(
            model=EMBED_MODEL,
            contents=texts,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        return [list(e.values) for e in result.embeddings]
