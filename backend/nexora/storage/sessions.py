"""All SQL for the sessions table, plus the questions that belong to a session."""

from __future__ import annotations

import json
import uuid

from db_engine.sqlite import connect, row_to_dict


def _to_json_or_none(value):
    return json.dumps(value) if value else None


def create_session(*, role, level, difficulty, job_description, resume, mode, settings, questions,
                   default_category, retry_of=None, source_uid=None) -> int:
    """Saves a session and its main questions in one transaction. Returns the new session id."""
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO sessions (role, level, difficulty, job_description, resume, mode, uid, settings_json, retry_of, source_uid) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (role, level, difficulty, job_description, resume, mode, str(uuid.uuid4()),
             _to_json_or_none(settings), retry_of, source_uid),
        )
        session_id = cursor.lastrowid
        for position, question in enumerate(questions, start=1):
            category = question.get("category") or default_category
            connection.execute(
                "INSERT INTO questions (session_id, position, text, category, topic, key_points) VALUES (?,?,?,?,?,?)",
                (session_id, float(position), question["text"], category,
                 question.get("topic"), _to_json_or_none(question.get("key_points"))),
            )
    return session_id


def find_session_id_by_uid(uid: str) -> int | None:
    with connect() as connection:
        row = connection.execute("SELECT id FROM sessions WHERE uid=?", (uid,)).fetchone()
    return row["id"] if row else None


def get_session(session_id: int) -> dict | None:
    """The session row with settings and summary parsed, or None."""
    with connect() as connection:
        row = connection.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
    return row_to_dict(row, ["summary_json", "settings_json"])


def get_session_with_questions(session_id: int) -> dict | None:
    """The session plus every question (follow-ups included), each joined with its answer."""
    session = get_session(session_id)
    if not session:
        return None
    with connect() as connection:
        rows = connection.execute(
            """SELECT q.*, a.transcript, a.metrics_json, a.evaluation_json, a.video_path
               FROM questions q LEFT JOIN answers a ON a.question_id = q.id
               WHERE q.session_id=? ORDER BY q.position""",
            (session_id,),
        ).fetchall()
    session["summary"] = session.pop("summary_json")
    session["settings"] = session.pop("settings_json")  # None for sessions made before settings were saved
    with connect() as connection:
        usage_rows = connection.execute(
            "SELECT question_id, step, tokens, ms FROM llm_usage WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()
    session["usage_steps"] = [dict(row) for row in usage_rows]
    session["questions"] = []
    for row in rows:
        question = row_to_dict(row, ["metrics_json", "evaluation_json", "key_points"])
        question["metrics"] = question.pop("metrics_json")
        question["evaluation"] = question.pop("evaluation_json")
        session["questions"].append(question)
    return session


def list_sessions() -> list[dict]:
    """Every session, newest first, with its score and hire signal when it has been finished."""
    with connect() as connection:
        rows = connection.execute(
            """SELECT s.id, s.uid, s.retry_of, s.source_uid, s.role, s.level, s.difficulty, s.mode, s.created_at, s.finished_at, s.tokens_used, s.llm_ms, s.settings_json,
                      json_extract(s.summary_json, '$.overall_score') AS overall_score,
                      json_extract(s.summary_json, '$.hire_signal') AS hire_signal
               FROM sessions s ORDER BY s.id DESC"""
        ).fetchall()
    sessions = [row_to_dict(row, ["settings_json"]) for row in rows]
    for session in sessions:
        session["settings"] = session.pop("settings_json")
    return sessions


def add_usage(session_id: int, tokens: int, milliseconds: int, step: str, question_id: int | None = None):
    """Adds to the session's running totals of LLM tokens and wait time, and records which step spent them."""
    with connect() as connection:
        connection.execute(
            "UPDATE sessions SET tokens_used=COALESCE(tokens_used,0)+?, llm_ms=COALESCE(llm_ms,0)+? WHERE id=?",
            (tokens, milliseconds, session_id),
        )
        connection.execute(
            "INSERT INTO llm_usage (session_id, question_id, step, tokens, ms) VALUES (?,?,?,?,?)",
            (session_id, question_id, step, tokens, milliseconds),
        )


def save_summary(session_id: int, summary: dict):
    """Stores the final debrief and marks the session finished."""
    with connect() as connection:
        connection.execute(
            "UPDATE sessions SET summary_json=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
            (json.dumps(summary), session_id),
        )


def delete_session(session_id: int) -> bool:
    """Deletes the session with its questions and answers. Returns False if it did not exist."""
    with connect() as connection:
        if not connection.execute("SELECT id FROM sessions WHERE id=?", (session_id,)).fetchone():
            return False
        question_rows = connection.execute("SELECT id FROM questions WHERE session_id=?", (session_id,)).fetchall()
        question_ids = [row["id"] for row in question_rows]
        if question_ids:
            placeholders = ",".join("?" * len(question_ids))
            connection.execute(f"DELETE FROM answers WHERE question_id IN ({placeholders})", question_ids)
        connection.execute("DELETE FROM llm_usage WHERE session_id=?", (session_id,))
        connection.execute("DELETE FROM questions WHERE session_id=?", (session_id,))
        connection.execute("DELETE FROM sessions WHERE id=?", (session_id,))
    return True
