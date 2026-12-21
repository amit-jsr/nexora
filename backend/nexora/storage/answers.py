"""SQL for answers: the recording, its transcript and its score."""

from __future__ import annotations

import json

from db_engine.sqlite import connect, row_to_dict


def get_answer(question_id: int) -> dict | None:
    """The raw answer row. metrics_json and evaluation_json are still JSON text."""
    with connect() as connection:
        row = connection.execute("SELECT * FROM answers WHERE question_id=?", (question_id,)).fetchone()
    return row_to_dict(row)


def save_recording(question_id: int, video_path: str):
    """Creates the answer, or replaces it on a re-record (which clears the old transcript and score)."""
    with connect() as connection:
        connection.execute(
            "INSERT OR REPLACE INTO answers (question_id, video_path) VALUES (?,?)",
            (question_id, video_path),
        )


def save_transcript(question_id: int, transcript: str, metrics: dict):
    with connect() as connection:
        connection.execute(
            "UPDATE answers SET transcript=?, metrics_json=? WHERE question_id=?",
            (transcript, json.dumps(metrics), question_id),
        )


def save_evaluation(question_id: int, evaluation: dict):
    with connect() as connection:
        connection.execute(
            "UPDATE answers SET evaluation_json=? WHERE question_id=?",
            (json.dumps(evaluation), question_id),
        )
