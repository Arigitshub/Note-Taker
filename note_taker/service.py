"""Domain logic for the Note Taker application."""
from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from typing import Iterable, List, Optional

from .models import Note, normalise_tags


class NoteNotFoundError(LookupError):
    """Raised when a note cannot be found for the provided criteria."""


class NotesService:
    """High level API for interacting with notes."""

    def __init__(self, connection: sqlite3.Connection):
        self._connection = connection

    # ------------------------------------------------------------------
    # Creation
    def create_note(self, title: str, content: str, tags: Optional[Iterable[str]] = None) -> Note:
        """Persist and return a newly created note."""
        now = datetime.now(UTC)
        normalised_tags = normalise_tags(tags or [])
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO notes(title, content, tags, created_at, updated_at)
            VALUES(?, ?, ?, ?, ?)
            """,
            (
                title.strip(),
                content.strip(),
                ",".join(normalised_tags),
                now.isoformat(),
                now.isoformat(),
            ),
        )
        self._connection.commit()
        note_id = cursor.lastrowid
        return self.get_note(note_id)

    # ------------------------------------------------------------------
    # Retrieval
    def get_note(self, note_id: int) -> Note:
        """Return the note with the given ``note_id``."""
        cursor = self._connection.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        if row is None:
            raise NoteNotFoundError(f"Note {note_id} does not exist.")
        return Note.from_row(row)

    def list_notes(
        self,
        *,
        tags: Optional[Iterable[str]] = None,
        search: Optional[str] = None,
        limit: Optional[int] = None,
        sort: str = "-updated_at",
    ) -> List[Note]:
        """Return a list of notes matching the provided filters."""
        where_clauses: List[str] = []
        parameters: List[object] = []

        if tags:
            for tag in normalise_tags(tags):
                where_clauses.append("tags LIKE ?")
                parameters.append(f"%{tag}%")

        if search:
            like_term = f"%{search.strip()}%"
            where_clauses.append("(title LIKE ? OR content LIKE ?)")
            parameters.extend((like_term, like_term))

        order_clause = self._parse_sort(sort)
        limit_clause = f"LIMIT {int(limit)}" if limit else ""
        where = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        cursor = self._connection.cursor()
        cursor.execute(
            f"SELECT * FROM notes {where} {order_clause} {limit_clause}".strip(),
            parameters,
        )
        rows = cursor.fetchall()
        return [Note.from_row(row) for row in rows]

    # ------------------------------------------------------------------
    # Mutation
    def update_note(
        self,
        note_id: int,
        *,
        title: Optional[str] = None,
        content: Optional[str] = None,
        tags: Optional[Iterable[str]] = None,
    ) -> Note:
        """Update an existing note and return the persisted record."""
        existing = self.get_note(note_id)
        new_title = existing.title if title is None else title.strip()
        new_content = existing.content if content is None else content.strip()
        new_tags = existing.tags if tags is None else normalise_tags(tags)
        now = datetime.now(UTC).isoformat()

        cursor = self._connection.cursor()
        cursor.execute(
            """
            UPDATE notes
            SET title = ?, content = ?, tags = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_title, new_content, ",".join(new_tags), now, note_id),
        )
        self._connection.commit()
        return self.get_note(note_id)

    def delete_note(self, note_id: int) -> None:
        """Delete a note from the database."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cursor.rowcount == 0:
            raise NoteNotFoundError(f"Note {note_id} does not exist.")
        self._connection.commit()

    # ------------------------------------------------------------------
    # Export
    def export_notes(self) -> List[dict]:
        """Return notes as dictionaries suitable for JSON serialisation."""
        return [note.as_dict() for note in self.list_notes()]

    # ------------------------------------------------------------------
    # Internal utilities
    @staticmethod
    def _parse_sort(sort_expression: str) -> str:
        valid_fields = {"title", "created_at", "updated_at"}
        direction = "ASC"
        field = sort_expression
        if sort_expression.startswith("-"):
            direction = "DESC"
            field = sort_expression[1:]
        if field not in valid_fields:
            raise ValueError(
                f"Invalid sort field '{field}'. Valid options: {', '.join(sorted(valid_fields))}."
            )
        return f"ORDER BY {field} {direction}"


__all__ = ["NoteNotFoundError", "NotesService"]
