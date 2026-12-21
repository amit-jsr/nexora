"""Create the interview tables and add any column an older database is missing."""

from __future__ import annotations

import uuid

from config.settings import settings
from db_engine.sqlite import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL,
    level TEXT,
    difficulty TEXT,
    job_description TEXT,
    resume TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    summary_json TEXT
);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    position REAL NOT NULL,
    text TEXT NOT NULL,
    category TEXT,
    parent_id INTEGER REFERENCES questions(id)
);
CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL UNIQUE REFERENCES questions(id),
    video_path TEXT,
    transcript TEXT,
    metrics_json TEXT,
    evaluation_json TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS llm_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    question_id INTEGER REFERENCES questions(id),
    step TEXT NOT NULL,
    tokens INTEGER NOT NULL,
    ms INTEGER NOT NULL
);
"""


def ensure_schema() -> None:
    """Create the tables, and add any column an older database is missing. Safe to re-run."""
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    with connect() as connection:
        connection.execute("PRAGMA journal_mode=WAL")  # readers no longer block the writer; stored in the file
        connection.executescript(SCHEMA)
        _migrate(connection)


# Columns added after the first version. A database made before them gets them added on startup.
NEW_COLUMNS = {
    "sessions": {
        "difficulty": "TEXT",
        "mode": "TEXT DEFAULT 'personalized'",
        "uid": "TEXT",  # random id used in page URLs instead of the counter
        "settings_json": "TEXT",  # every choice made on the setup form
        "retry_of": "TEXT",  # uid of the attempt this one retries
        "source_uid": "TEXT",  # uid of the first attempt in the chain
        "tokens_used": "INTEGER",  # LLM tokens spent on this interview
        "llm_ms": "INTEGER",  # time spent waiting on the LLM
        "finished_at": "TEXT",
    },
    "questions": {
        "topic": "TEXT",
        "key_points": "TEXT",  # JSON list
    },
}


def _migrate(connection) -> None:
    for table, columns in NEW_COLUMNS.items():
        existing = {row["name"] for row in connection.execute(f"PRAGMA table_info({table})").fetchall()}
        for name, definition in columns.items():
            if name not in existing:
                connection.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
    for row in connection.execute("SELECT id FROM sessions WHERE uid IS NULL").fetchall():
        connection.execute("UPDATE sessions SET uid=? WHERE id=?", (str(uuid.uuid4()), row["id"]))
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sessions_uid ON sessions(uid)")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_questions_session ON questions(session_id)")
