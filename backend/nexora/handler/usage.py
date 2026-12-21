"""Count the LLM tokens and wait time spent on a piece of work, and add them to the session."""

from __future__ import annotations

from contextlib import contextmanager

from llm_engine import llm_caller
from nexora.storage import sessions as session_store


def save_usage(session_id: int, usage: llm_caller.Usage, step: str, question_id: int | None = None) -> None:
    """Add the tokens and LLM time of one step to the session's totals, and record the step."""
    if usage.tokens or usage.ms:
        session_store.add_usage(session_id, usage.tokens, usage.ms, step, question_id)


@contextmanager
def track_usage(session_id: int | None = None, step: str = "", question_id: int | None = None):
    """Record LLM usage inside the block, also when it fails (the tokens were still spent).
    With no session_id, the caller saves it later with save_usage once the session exists.
    step names the piece of work (for example "score_answer"); question_id ties it to one question."""
    usage = llm_caller.Usage()
    token = llm_caller.current_usage.set(usage)
    try:
        yield usage
    finally:
        llm_caller.current_usage.reset(token)
        if session_id is not None:
            save_usage(session_id, usage, step, question_id)
