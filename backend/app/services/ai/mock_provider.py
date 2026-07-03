import json
from pathlib import Path

from app.services.ai.types import CompletionResult

FIXTURES_DIR = Path(__file__).resolve().parents[3] / "fixtures"


class MockProvider:
    name = "mock"

    def __init__(self) -> None:
        self._completions = self._load("completions.json")
        self._embeddings = self._load("embeddings.json")

    def _load(self, filename: str) -> dict:
        path = FIXTURES_DIR / filename
        if path.exists():
            return json.loads(path.read_text())
        return {}

    async def complete(
        self,
        messages: list[dict],
        *,
        model_tier: str = "fast",
        max_tokens: int = 1024,
        json_schema: dict | None = None,
        stream: bool = False,
    ) -> CompletionResult:
        key = messages[-1]["content"][:80] if messages else "default"
        content = self._completions.get(key, self._completions.get("default", "Mock response."))
        if json_schema:
            content = json.dumps({"result": content})
        return CompletionResult(content=content, provider="mock", model="mock", tokens_in=10, tokens_out=20)

    async def embed(self, texts: list[str]) -> list[list[float]]:
        dim = 768
        results = []
        for i, text in enumerate(texts):
            vec = [0.01 * ((hash(text) + j) % 100) for j in range(dim)]
            results.append(vec)
        return results

    async def transcribe(self, audio: bytes) -> str:
        return "This is a mock transcription of the voice answer."
