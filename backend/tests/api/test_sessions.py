"""The session endpoints: create, validation, open, retry, delete, finish and history."""

from llm_engine import llm_caller
from nexora.agent import evaluation_agent, question_agent
from tests.stubs import EVALUATION, SUMMARY, TWO_QUESTIONS

REAL_GENERATE_QUESTIONS = question_agent.generate_questions  # kept before the fixture swaps in a stub


def test_create_session_saves_questions_and_settings(create_session):
    session = create_session()
    assert [q["text"] for q in session["questions"]] == ["Q1?", "Q2?"]
    assert [q["category"] for q in session["questions"]] == ["technical", "technical"]
    assert session["settings"]["num_questions"] == 2


def test_personalized_session_without_resume_or_job_description_is_rejected(client):
    response = client.post("/api/sessions", json={"role": "Dev"})
    assert response.status_code == 400
    assert "resume or a job description" in response.json()["detail"]


def test_unknown_difficulty_is_rejected_with_a_text_message(client):
    response = client.post("/api/sessions", json={"role": "Dev", "resume": "x", "difficulty": "impossible"})
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_empty_role_is_rejected(client):
    assert client.post("/api/sessions", json={"role": "  ", "resume": "x"}).status_code == 422


def test_topic_session_needs_no_resume(client, monkeypatch):
    monkeypatch.setattr(question_agent, "generate_topic_questions", lambda *args, **kwargs: TWO_QUESTIONS)
    response = client.post("/api/sessions", json={"role": "Dev", "mode": "topic", "num_questions": 2})
    assert response.status_code == 200
    assert [q["category"] for q in response.json()["questions"]] == ["technical", "concept"]


def test_model_reply_with_too_few_topic_questions_is_rejected(client, monkeypatch):
    monkeypatch.setattr(llm_caller, "call_json", lambda *args, **kwargs: {"questions": [{"text": "only one"}]})
    response = client.post("/api/sessions", json={"role": "Dev", "mode": "topic", "num_questions": 3})
    assert response.status_code == 502
    assert "1 questions for 3 subtopics" in response.json()["detail"]


def test_model_reply_without_questions_gives_a_clear_error(client, monkeypatch):
    monkeypatch.setattr(question_agent, "generate_questions", REAL_GENERATE_QUESTIONS)  # the fixture replaced it
    monkeypatch.setattr(llm_caller, "call_json", lambda *args, **kwargs: {})
    response = client.post("/api/sessions", json={"role": "Dev", "resume": "x"})
    assert response.status_code == 502
    assert "the model returned no questions" in response.json()["detail"]


def test_open_session_by_uid(client, create_session):
    session = create_session()
    assert client.get(f"/api/sessions/by-uid/{session['uid']}").json()["id"] == session["id"]


def test_unknown_session_returns_404(client):
    response = client.get("/api/sessions/99999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Session not found"}


def test_retry_copies_main_questions_and_links_back(client, create_session):
    session = create_session()
    retry = client.post(f"/api/sessions/{session['id']}/retry").json()
    assert retry["retry_of"] == session["uid"]
    assert retry["source_uid"] == session["uid"]
    assert len(retry["questions"]) == 2


def test_delete_session_removes_it(client, create_session):
    session = create_session()
    assert client.delete(f"/api/sessions/{session['id']}").json() == {"deleted": session["id"]}
    assert client.delete(f"/api/sessions/{session['id']}").status_code == 404


def test_finish_without_answers_is_rejected(client, create_session):
    session = create_session()
    assert client.post(f"/api/sessions/{session['id']}/finish").status_code == 400


def test_finish_scores_missing_answers_and_writes_the_summary(client, calls, create_session, record_answer):
    session = create_session()
    for question in session["questions"]:
        record_answer(question["id"])
    finished = client.post(f"/api/sessions/{session['id']}/finish").json()
    assert finished["summary"] == SUMMARY
    assert finished["finished_at"] is not None
    assert [q["evaluation"] for q in finished["questions"]] == [EVALUATION, EVALUATION]
    assert calls.evaluate == 2


def test_finish_can_be_retried_after_a_scoring_failure(client, monkeypatch, calls, create_session, record_answer):
    session = create_session()
    for question in session["questions"]:
        record_answer(question["id"])
    real_evaluate = evaluation_agent.evaluate_answer
    attempts = {"count": 0}

    def fail_on_second_answer(*args, **kwargs):
        attempts["count"] += 1
        if attempts["count"] == 2:
            raise RuntimeError("quota exceeded")
        return real_evaluate(*args, **kwargs)

    monkeypatch.setattr(evaluation_agent, "evaluate_answer", fail_on_second_answer)
    assert client.post(f"/api/sessions/{session['id']}/finish").status_code == 502
    finished = client.post(f"/api/sessions/{session['id']}/finish").json()
    assert finished["summary"] == SUMMARY
    assert calls.evaluate == 2  # the first answer kept its score; only the failed one was scored again


def test_finish_does_not_score_an_answer_again(client, calls, create_session, record_answer):
    session = create_session()
    first_question_id = session["questions"][0]["id"]
    record_answer(first_question_id)
    client.post(f"/api/questions/{first_question_id}/score")
    client.post(f"/api/sessions/{session['id']}/finish")
    assert calls.evaluate == 1


def test_history_shows_score_and_decision_after_finish(client, create_session, record_answer):
    session = create_session()
    record_answer(session["questions"][0]["id"])
    client.post(f"/api/sessions/{session['id']}/finish")
    listed = client.get("/api/sessions").json()[0]
    assert (listed["overall_score"], listed["hire_signal"]) == (7, "yes")
    assert "summary_json" not in listed
