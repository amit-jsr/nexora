"""The app starts and serves history and setup even when something heavy cannot load."""

from fastapi.testclient import TestClient

import main
from speech_engine import whisper_engine


def test_app_still_starts_when_whisper_cannot_be_loaded(client, monkeypatch):
    def cannot_load():
        raise OSError("no internet")
    monkeypatch.setattr(whisper_engine, "get_model", cannot_load)
    with TestClient(main.app) as started:  # as a context manager, so the startup code runs
        assert started.get("/api/topics").status_code == 200
        assert started.get("/api/sessions").status_code == 200
