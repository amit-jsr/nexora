"""Every setting the backend reads, loaded once from .env and the environment."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


class Settings(BaseModel):
    log_level: str

    db_path: Path
    recordings_dir: Path
    frontend_dir: Path

    # Question generation, scoring and the session summary: not latency-sensitive (each runs once per
    # session or once per answer at finish), so it is worth spending on quality.
    openai_model: str
    # Only the real-time follow-up check, which runs right after a spoken answer and blocks the
    # interview flow: optimized for low latency and cost over depth.
    openai_follow_up_model: str

    whisper_model: str
    whisper_device: str  # "cpu", "cuda" or "auto"
    whisper_compute_type: str  # int8 for CPU, float16 for an NVIDIA GPU
    whisper_beam_size: int  # 1 = greedy decoding: faster, and usually near-identical text


def load_settings() -> Settings:
    return Settings(
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        db_path=ROOT / "data" / "interviews.db",
        recordings_dir=ROOT / "data" / "recordings",
        frontend_dir=ROOT / "frontend",
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1"),
        openai_follow_up_model=os.getenv("OPENAI_FOLLOW_UP_MODEL", "gpt-4.1-mini"),
        whisper_model=os.getenv("WHISPER_MODEL", "small"),
        whisper_device=os.getenv("WHISPER_DEVICE", "auto"),
        whisper_compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "int8"),
        whisper_beam_size=int(os.getenv("WHISPER_BEAM_SIZE", "1")),
    )


settings = load_settings()
