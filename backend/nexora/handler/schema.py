"""The shape of a new-session request, and the settings saved with each session."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Level = Literal["Junior", "Mid-level", "Senior", "Lead / Staff", "Principal / Architect"]
Difficulty = Literal["easy", "medium", "hard"]
QuestionStyle = Literal["concept", "scenario", "debugging", "trade_off", "design"]

MAX_TEXT_LENGTH = 50_000  # a resume or job description; keeps one request from sending a huge prompt


class NewSession(BaseModel):
    """Body of POST /api/sessions: everything chosen on the setup form."""
    model_config = ConfigDict(str_strip_whitespace=True)

    role: str = Field(min_length=1, max_length=200)
    level: Level | None = None
    job_description: str | None = Field(None, max_length=MAX_TEXT_LENGTH)
    resume: str | None = Field(None, max_length=MAX_TEXT_LENGTH)
    num_questions: int = Field(6, ge=1, le=30)
    focus: str | None = Field(None, max_length=500)
    difficulty: Difficulty | None = None
    mode: Literal["personalized", "topic"] = "personalized"
    topics: list[str] | None = None  # topic mode only; empty/None = all topics
    style: QuestionStyle | None = None  # topic mode only; None = mixed
    focus_preset: str | None = None  # the focus option picked on the form (balanced, technical_only, ...)
    tts: bool = True                 # read questions aloud
    followups: bool = True           # ask follow-up questions

    def settings(self) -> SessionSettings:
        return SessionSettings(
            num_questions=self.num_questions, focus=self.focus, focus_preset=self.focus_preset,
            topics=self.topics or [], style=self.style, tts=self.tts, followups=self.followups,
        )


class SessionSettings(BaseModel):
    """What is stored in sessions.settings_json, so resuming or retaking reuses the original choices."""
    num_questions: int
    focus: str | None = None
    focus_preset: str | None = None
    topics: list[str] = []
    style: str | None = None
    tts: bool = True
    followups: bool = True
