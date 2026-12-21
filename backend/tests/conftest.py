"""Shared test setup: a temporary database and recordings folder, and Whisper and the LLM replaced by stubs."""

import time

import pytest
from fastapi.testclient import TestClient

import main
from config.settings import settings
from nexora.agent import evaluation_agent, follow_up_agent, question_agent
from nexora.storage.schema import ensure_schema
from speech_engine import whisper_engine
from tests.stubs import EVALUATION, HEARD, SUMMARY, TWO_QUESTIONS, Calls


@pytest.fixture
def calls():
    return Calls()


@pytest.fixture
def client(tmp_path, monkeypatch, calls):
    monkeypatch.setattr(settings, "db_path", tmp_path / "test.db")
    monkeypatch.setattr(settings, "recordings_dir", tmp_path / "recordings")

    def transcribe(path):
        calls.transcribe += 1
        time.sleep(0.05)
        return HEARD

    def evaluate(*args, **kwargs):
        calls.evaluate += 1
        time.sleep(0.2)  # long enough for a second request to arrive while this one runs
        return EVALUATION

    def check_follow_up(*args, **kwargs):
        calls.follow_up += 1
        return "Why Redis?"

    monkeypatch.setattr(question_agent, "generate_questions", lambda *args, **kwargs: TWO_QUESTIONS)
    monkeypatch.setattr(whisper_engine, "transcribe", transcribe)
    monkeypatch.setattr(evaluation_agent, "evaluate_answer", evaluate)
    monkeypatch.setattr(follow_up_agent, "check_follow_up", check_follow_up)
    monkeypatch.setattr(evaluation_agent, "summarize_session", lambda *args, **kwargs: SUMMARY)
    ensure_schema()
    return TestClient(main.app)  # not used as a context manager, so Whisper is not loaded


@pytest.fixture
def create_session(client):
    def create():
        response = client.post("/api/sessions", json={"role": "Dev", "resume": "Built things", "num_questions": 2})
        return response.json()
    return create


@pytest.fixture
def record_answer(client):
    def record(question_id):
        client.post(f"/api/questions/{question_id}/answer", files={"file": ("a.webm", b"xx")})
    return record
