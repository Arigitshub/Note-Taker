"""Database utilities for the note_taker package."""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

APP_DIR = Path(os.environ.get("NOTE_TAKER_HOME", Path.home() / ".local" / "share" / "note_taker"))
DB_PATH = APP_DIR / "notes.db"

SCHEMA_VERSION = 1


class DatabaseError(RuntimeError):
    """Raised when the database cannot be initialised or queried."""


def ensure_app_directory(path: Path = APP_DIR) -> None:
    """Ensure the application directory exists."""
    path.mkdir(parents=True, exist_ok=True)


@contextmanager
def connect(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    """Context manager yielding a SQLite connection.

    Parameters
    ----------
    db_path:
        Optional path to the SQLite database. Defaults to :data:`DB_PATH`.
    """

    target = Path(db_path) if db_path is not None else DB_PATH
    ensure_app_directory(target.parent)

    try:
        connection = sqlite3.connect(target)
        connection.row_factory = sqlite3.Row
        with connection:
            initialise(connection)
        yield connection
    except sqlite3.Error as exc:  # pragma: no cover - defensive.
        raise DatabaseError(str(exc)) from exc
    finally:
        try:
            connection.close()
        except NameError:
            pass


def initialise(connection: sqlite3.Connection) -> None:
    """Create the notes schema when required."""
    cursor = connection.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            tags TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        """
    )

    current_version = get_schema_version(cursor)
    if current_version is None:
        set_schema_version(cursor, SCHEMA_VERSION)
    elif current_version != SCHEMA_VERSION:
        raise DatabaseError(
            f"Unsupported schema version: {current_version}; expected {SCHEMA_VERSION}."
        )


def get_schema_version(cursor: sqlite3.Cursor) -> Optional[int]:
    """Return the schema version stored in the database."""
    cursor.execute("SELECT value FROM meta WHERE key = 'schema_version'")
    row = cursor.fetchone()
    if row is None:
        return None
    return int(row[0])


def set_schema_version(cursor: sqlite3.Cursor, version: int) -> None:
    """Persist the schema version to the database."""
    cursor.execute(
        "REPLACE INTO meta(key, value) VALUES('schema_version', ?)",
        (str(version),),
    )


__all__ = [
    "APP_DIR",
    "DB_PATH",
    "DatabaseError",
    "connect",
    "ensure_app_directory",
]
