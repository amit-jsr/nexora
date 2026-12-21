"""Creating the tables, and bringing a database made by an older version up to date."""

import sqlite3

from config.settings import settings
from nexora.storage.schema import NEW_COLUMNS, ensure_schema

OLD_SESSIONS_TABLE = """
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL, level TEXT, difficulty TEXT,
    job_description TEXT, resume TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, summary_json TEXT
);
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER NOT NULL REFERENCES sessions(id),
    position REAL NOT NULL, text TEXT NOT NULL, category TEXT, parent_id INTEGER REFERENCES questions(id)
);
"""


def columns_of(table):
    with sqlite3.connect(settings.db_path) as connection:
        return {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}


def test_old_database_gets_the_new_columns_and_every_session_gets_a_uid(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "old.db")
    with sqlite3.connect(settings.db_path) as connection:
        connection.executescript(OLD_SESSIONS_TABLE)
        connection.execute("INSERT INTO sessions (role) VALUES ('Old interview')")

    ensure_schema()

    for table, columns in NEW_COLUMNS.items():
        assert set(columns) <= columns_of(table)
    with sqlite3.connect(settings.db_path) as connection:
        assert connection.execute("SELECT uid FROM sessions").fetchone()[0]


def test_running_the_schema_twice_changes_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "new.db")
    ensure_schema()
    before = columns_of("sessions")
    ensure_schema()
    assert columns_of("sessions") == before
