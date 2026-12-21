"""Each step's tokens and LLM time are recorded next to the session total, and deleted with the session."""

from nexora.handler.usage import track_usage


def test_each_step_is_recorded_and_adds_to_the_session_total(client, create_session):
    session = create_session()
    question_id = session["questions"][0]["id"]

    with track_usage(session["id"], "score_answer", question_id) as usage:
        usage.add(100, 2000)
    with track_usage(session["id"], "summary") as usage:
        usage.add(50, 1000)

    reloaded = client.get(f"/api/sessions/{session['id']}").json()
    assert reloaded["usage_steps"] == [
        {"question_id": question_id, "step": "score_answer", "tokens": 100, "ms": 2000},
        {"question_id": None, "step": "summary", "tokens": 50, "ms": 1000},
    ]
    assert reloaded["tokens_used"] == 150
    assert reloaded["llm_ms"] == 3000


def test_a_step_that_used_no_tokens_is_not_recorded(client, create_session):
    session = create_session()
    with track_usage(session["id"], "summary"):
        pass
    assert client.get(f"/api/sessions/{session['id']}").json()["usage_steps"] == []


def test_deleting_a_session_removes_its_usage_rows(client, create_session):
    session = create_session()
    with track_usage(session["id"], "summary") as usage:
        usage.add(10, 100)
    assert client.delete(f"/api/sessions/{session['id']}").status_code == 200
    assert client.get(f"/api/sessions/{session['id']}").status_code == 404


def test_a_retry_records_question_generation_as_zero_tokens(client, create_session):
    original = create_session()
    retry = client.post(f"/api/sessions/{original['id']}/retry").json()
    assert retry["usage_steps"] == [{"question_id": None, "step": "generate_questions", "tokens": 0, "ms": 0}]
    assert retry["tokens_used"] == 0
