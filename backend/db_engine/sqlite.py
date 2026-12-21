"""A SQLite connection with the settings every query needs. Knows nothing about the app's tables."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager

from config.settings import settings


@contextmanager
def connect():
    # A write that finds the database busy (for example an upload during a background score)
    # waits up to 15 seconds instead of failing straight away.
    connection = sqlite3.connect(settings.db_path, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")  # per connection, so it is set on every open
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def row_to_dict(row, json_fields=()):
    """Turn a row into a dict and parse the listed columns from JSON text."""
    if row is None:
        return None
    result = dict(row)
    for field in json_fields:
        if result.get(field):
            result[field] = json.loads(result[field])
    return result
