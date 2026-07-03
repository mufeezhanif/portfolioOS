import time

import httpx

from app.core.config import get_settings
from app.services.ai.types import CompletionResult

settings = get_settings()

MODELS = {"fast": "llama-3.3-70b-versatile", "smart": "llama-3.3-70b-versatile"}


class GroqProvider:
    name = "groq"
    BASE = "https://api.groq.com/openai/v1"

    def __init__(self) -> None:
        self.api_key = settings.GROQ_API_KEY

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
        if not self.api_key:
            raise RuntimeError("Groq API key not configured")
        model = MODELS.get(model_tier, MODELS["fast"])
        body: dict = {"model": model, "messages": messages, "max_tokens": max_tokens}
        if json_schema:
            body["response_format"] = {"type": "json_object"}
        start = time.monotonic()
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                f"{self.BASE}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=body,
            )
            r.raise_for_status()
            data = r.json()
        latency = int((time.monotonic() - start) * 1000)
        usage = data.get("usage", {})
        return CompletionResult(
            content=data["choices"][0]["message"]["content"],
            provider="groq",
            model=model,
            tokens_in=usage.get("prompt_tokens", 0),
            tokens_out=usage.get("completion_tokens", 0),
            latency_ms=latency,
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("Groq does not provide embeddings")

    async def transcribe(self, audio: bytes) -> str:
        if not self.api_key:
            raise RuntimeError("Groq API key not configured")
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(
                f"{self.BASE}/audio/transcriptions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                files={"file": ("audio.webm", audio, "audio/webm")},
                data={"model": "whisper-large-v3"},
            )
            r.raise_for_status()
            return r.json()["text"]
