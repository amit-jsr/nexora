"""The only door to the model: one JSON call, with token and wait-time counting."""

from __future__ import annotations

import contextvars
import json
import time
from functools import lru_cache

from openai import OpenAI


@lru_cache(maxsize=1)
def client() -> OpenAI:
    return OpenAI(timeout=30.0)  # reads OPENAI_API_KEY from the environment; fail fast rather than hang


class Usage:
    """Tokens and LLM wait time for one piece of work."""

    def __init__(self) -> None:
        self.tokens = 0
        self.ms = 0

    def add(self, tokens: int, ms: int) -> None:
        self.tokens += tokens
        self.ms += ms


current_usage: contextvars.ContextVar = contextvars.ContextVar("llm_usage", default=None)


def call_json(system_prompt: str, user_message: str, *, model: str, temperature: float = 0.4) -> dict:
    """Send one system + user message and return the model's JSON reply. Counts usage if a Usage is active."""
    started_at = time.perf_counter()
    response = client().chat.completions.create(
        model=model,
        temperature=temperature,
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_message}],
    )
    usage = current_usage.get()
    if usage is not None:
        usage.add(getattr(response.usage, "total_tokens", 0) or 0, int((time.perf_counter() - started_at) * 1000))
    content = response.choices[0].message.content
    if not content:
        raise ValueError("the model returned an empty reply")
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        raise ValueError("the model's reply was not valid JSON") from None
