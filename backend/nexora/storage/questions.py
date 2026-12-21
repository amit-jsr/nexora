"""SQL for a single question, and for adding a follow-up to one."""

from __future__ import annotations

from db_engine.sqlite import connect, row_to_dict


def get_question(question_id: int) -> dict | None:
    """The question row, with key_points as a list (or None)."""
    with connect() as connection:
        row = connection.execute("SELECT * FROM questions WHERE id=?", (question_id,)).fetchone()
    return row_to_dict(row, ["key_points"])


def find_follow_up(parent_question_id: int) -> dict | None:
    """The follow-up already asked for this question, or None."""
    with connect() as connection:
        row = connection.execute(
            "SELECT id, text, category, parent_id FROM questions WHERE parent_id=?", (parent_question_id,)
        ).fetchone()
    return row_to_dict(row)


def add_follow_up(parent_question: dict, text: str) -> dict:
    """Saves a follow-up right after its parent question (position + 0.5)."""
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO questions (session_id, position, text, category, parent_id) VALUES (?,?,?,?,?)",
            (parent_question["session_id"], parent_question["position"] + 0.5, text,
             parent_question["category"], parent_question["id"]),
        )
    return {"id": cursor.lastrowid, "text": text,
            "category": parent_question["category"], "parent_id": parent_question["id"]}
