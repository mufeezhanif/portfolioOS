"""Per-provider price table (USD per 1M tokens)."""

PRICES: dict[str, dict[str, float]] = {
    "groq": {"llama-3.3-70b-versatile": 0.59, "whisper-large-v3": 0.0},
    "gemini": {"gemini-2.5-flash": 0.15, "gemini-2.5-pro": 1.25, "text-embedding-004": 0.0},
    "anthropic": {"claude-haiku-4-5": 0.80, "claude-sonnet-4-5": 3.0},
    "mock": {"mock": 0.0},
}


def estimate_cost(provider: str, model: str, tokens_in: int, tokens_out: int) -> float:
    rate = PRICES.get(provider, {}).get(model, 1.0)
    return (tokens_in + tokens_out) / 1_000_000 * rate
