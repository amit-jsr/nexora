"""Ask the LLM to write the interview questions, and check that the reply is usable."""

from __future__ import annotations

from config.settings import settings
from llm_engine import llm_caller
from nexora.prompt.questions import (
    QUESTION_PROMPT,
    TOPIC_QUESTION_PROMPT,
    build_question_message,
    build_topic_question_message,
)


def _read_questions(reply: dict) -> list[dict]:
    """Return the questions from a model reply, or raise a clear error if the reply is not usable."""
    questions = reply.get("questions")
    if not isinstance(questions, list) or not questions:
        raise ValueError("the model returned no questions")
    for question in questions:
        if not isinstance(question, dict) or not str(question.get("text") or "").strip():
            raise ValueError("the model returned a question without text")
    return questions


def generate_questions(role, level, job_description, resume, question_count, focus, difficulty=None) -> list[dict]:
    """Questions based on a resume and/or job description."""
    message = build_question_message(role, level, job_description, resume, question_count, focus, difficulty)
    reply = llm_caller.call_json(QUESTION_PROMPT, message, model=settings.openai_model, temperature=0.8)
    return _read_questions(reply)[:question_count]


def generate_topic_questions(role, level, picks: list[dict], difficulty=None, style=None) -> list[dict]:
    """One question per picked subtopic, each with the key points a strong answer should cover."""
    message = build_topic_question_message(role, level, picks, difficulty, style)
    reply = llm_caller.call_json(TOPIC_QUESTION_PROMPT, message, model=settings.openai_model, temperature=0.8)
    questions = _read_questions(reply)
    if len(questions) < len(picks):
        raise ValueError(f"the model returned {len(questions)} questions for {len(picks)} subtopics")
    questions = questions[:len(picks)]
    for pick, question in zip(picks, questions, strict=True):
        question["topic"] = pick["topic"]  # trust our own sampling, not the model's echo
        question["subtopic"] = pick["subtopic"]
    return questions
