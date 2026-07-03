from dataclasses import dataclass, field
from typing import Any


@dataclass
class CompletionResult:
    content: str
    provider: str
    model: str
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: int = 0
    fallback_from: str | None = None


@dataclass
class StreamChunk:
    token: str
    done: bool = False
    meta: dict[str, Any] = field(default_factory=dict)


class AIUnavailableError(Exception):
    pass
