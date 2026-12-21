"""Ask the LLM to score one answer, and to write the debrief for the whole interview."""

from __future__ import annotations

from config.settings import settings
from llm_engine import llm_caller
from nexora.prompt.evaluation import (
    EVALUATION_PROMPT,
    SUMMARY_PROMPT,
    build_evaluation_message,
    build_summary_message,
)


def evaluate_answer(role, level, question, category, transcript, metrics, key_points=None) -> dict:
    """Scores 1-10 per dimension, strengths, improvements, missed points and a model answer."""
    message = build_evaluation_message(role, level, question, category, transcript, metrics, key_points)
    return llm_caller.call_json(EVALUATION_PROMPT, message, model=settings.openai_model, temperature=0.2)


def summarize_session(role, level, items: list[dict]) -> dict:
    """The overall score, hire signal, priorities and practice plan across all answers."""
    message = build_summary_message(role, level, items)
    return llm_caller.call_json(SUMMARY_PROMPT, message, model=settings.openai_model, temperature=0.3)
