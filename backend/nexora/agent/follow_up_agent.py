"""Ask the LLM whether a quick follow-up question is worth asking. Fast and cheap: it runs mid-interview."""

from __future__ import annotations

from config.settings import settings
from llm_engine import llm_caller
from nexora.prompt.follow_up import FOLLOW_UP_PROMPT, build_follow_up_message


def check_follow_up(role, level, question, category, transcript) -> str | None:
    """Return the follow-up question, or None when the answer does not need one."""
    message = build_follow_up_message(role, level, question, category, transcript)
    reply = llm_caller.call_json(FOLLOW_UP_PROMPT, message, model=settings.openai_follow_up_model, temperature=0.3)
    follow_up = reply.get("follow_up")
    return follow_up.strip() if isinstance(follow_up, str) and follow_up.strip() else None
