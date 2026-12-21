"""The question endpoints: upload an answer, score it, ask for a follow-up."""

import threading
import time

from nexora.agent import evaluation_agent, follow_up_agent
from nexora.handler import flow
from tests.stubs import EVALUATION


def test_uploaded_answer_is_saved_and_linked(client, create_session):
    session = create_session()
    question_id = session["questions"][0]["id"]
    response = client.post(f"/api/questions/{question_id}/answer", files={"file": ("a.webm", b"xx")})
    assert response.json() == {"saved": True}
    reopened = client.get(f"/api/sessions/{session['id']}").json()
    assert reopened["questions"][0]["video_url"].endswith(f"q{question_id}.webm")


def test_recording_with_an_unsafe_extension_is_saved_as_webm(client, create_session):
    session = create_session()
    question_id = session["questions"][0]["id"]
    client.post(f"/api/questions/{question_id}/answer", files={"file": ("page.html", b"<script>")})
    video_url = client.get(f"/api/sessions/{session['id']}").json()["questions"][0]["video_url"]
    assert video_url.endswith(f"q{question_id}.webm")


def test_empty_recording_is_rejected(client, create_session):
    question_id = create_session()["questions"][0]["id"]
    response = client.post(f"/api/questions/{question_id}/answer", files={"file": ("a.webm", b"")})
    assert response.status_code == 400
    assert response.json() == {"detail": "The recording is empty."}


def test_oversized_recording_is_rejected(client, monkeypatch, create_session):
    monkeypatch.setattr(flow, "MAX_RECORDING_BYTES", 3)
    question_id = create_session()["questions"][0]["id"]
    response = client.post(f"/api/questions/{question_id}/answer", files={"file": ("a.webm", b"toolong")})
    assert response.status_code == 400
    assert "too large" in response.json()["detail"]


def test_recording_again_clears_the_old_transcript_and_score(client, calls, create_session, record_answer):
    session = create_session()
    question_id = session["questions"][0]["id"]
    record_answer(question_id)
    client.post(f"/api/questions/{question_id}/score")
    record_answer(question_id)
    saved = client.get(f"/api/sessions/{session['id']}").json()["questions"][0]
    assert (saved["transcript"], saved["evaluation"]) == (None, None)
    client.post(f"/api/questions/{question_id}/score")
    assert calls.evaluate == 2


def test_recording_again_waits_for_a_score_that_is_still_running(client, create_session, record_answer):
    session = create_session()
    question_id = session["questions"][0]["id"]
    record_answer(question_id)
    scoring = threading.Thread(target=lambda: client.post(f"/api/questions/{question_id}/score"))
    scoring.start()
    time.sleep(0.1)  # the stub takes 0.2 s to score, so it is still running
    record_answer(question_id)
    scoring.join()
    saved = client.get(f"/api/sessions/{session['id']}").json()["questions"][0]
    assert saved["evaluation"] is None  # the old score did not land on the new recording


def test_scoring_failure_is_reported_and_leaves_no_score(client, monkeypatch, create_session, record_answer):
    def fail(*args, **kwargs):
        raise RuntimeError("quota exceeded")
    monkeypatch.setattr(evaluation_agent, "evaluate_answer", fail)
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    response = client.post(f"/api/questions/{question_id}/score")
    assert response.status_code == 502
    assert "Scoring failed: quota exceeded" in response.json()["detail"]


def test_score_without_a_recording_is_rejected(client, create_session):
    question_id = create_session()["questions"][0]["id"]
    assert client.post(f"/api/questions/{question_id}/score").status_code == 400


def test_score_transcribes_then_scores_and_saves_both(client, calls, create_session, record_answer):
    session = create_session()
    question_id = session["questions"][0]["id"]
    record_answer(question_id)
    assert client.post(f"/api/questions/{question_id}/score").json() == {"evaluation": EVALUATION}
    saved = client.get(f"/api/sessions/{session['id']}").json()["questions"][0]
    assert saved["transcript"] == "I used Redis"
    assert saved["metrics"]["word_count"] == 3
    assert saved["evaluation"] == EVALUATION
    assert (calls.transcribe, calls.evaluate) == (1, 1)


def test_scoring_the_same_answer_twice_uses_the_saved_score(client, calls, create_session, record_answer):
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    client.post(f"/api/questions/{question_id}/score")
    client.post(f"/api/questions/{question_id}/score")
    assert calls.evaluate == 1


def test_two_scores_at_the_same_time_run_the_scoring_once(client, calls, create_session, record_answer):
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    threads = [threading.Thread(target=lambda: client.post(f"/api/questions/{question_id}/score")) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert (calls.transcribe, calls.evaluate) == (1, 1)


def test_follow_up_is_saved_right_after_its_question(client, create_session, record_answer):
    session = create_session()
    question_id = session["questions"][0]["id"]
    record_answer(question_id)
    follow_up = client.post(f"/api/questions/{question_id}/follow-up").json()["follow_up_question"]
    assert follow_up["text"] == "Why Redis?"
    texts = [q["text"] for q in client.get(f"/api/sessions/{session['id']}").json()["questions"]]
    assert texts == ["Q1?", "Why Redis?", "Q2?"]


def test_asking_for_a_follow_up_twice_returns_the_same_one(client, calls, create_session, record_answer):
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    first = client.post(f"/api/questions/{question_id}/follow-up").json()["follow_up_question"]
    second = client.post(f"/api/questions/{question_id}/follow-up").json()["follow_up_question"]
    assert second["id"] == first["id"]
    assert calls.follow_up == 1


def test_no_follow_up_when_the_model_declines(client, monkeypatch, create_session, record_answer):
    monkeypatch.setattr(follow_up_agent, "check_follow_up", lambda *args, **kwargs: None)
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    assert client.post(f"/api/questions/{question_id}/follow-up").json() == {"follow_up_question": None}


def test_follow_up_to_a_follow_up_is_rejected(client, create_session, record_answer):
    question_id = create_session()["questions"][0]["id"]
    record_answer(question_id)
    follow_up_id = client.post(f"/api/questions/{question_id}/follow-up").json()["follow_up_question"]["id"]
    assert client.post(f"/api/questions/{follow_up_id}/follow-up").status_code == 400


def test_follow_up_on_unknown_question_returns_404(client):
    assert client.post("/api/questions/99999/follow-up").status_code == 404
