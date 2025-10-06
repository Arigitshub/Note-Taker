"""Command line interface for the Note Taker application."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from .database import DB_PATH, connect
from .models import Note
from .service import NoteNotFoundError, NotesService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="note-taker",
        description="A delightful command line note taking companion.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DB_PATH,
        help="Path to the SQLite database (defaults to ~/.local/share/note_taker/notes.db).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Create a new note.")
    add_parser.add_argument("title", help="Title for the note.")
    add_parser.add_argument("content", help="Body of the note.")
    add_parser.add_argument(
        "--tag",
        dest="tags",
        action="append",
        default=[],
        help="Tag to apply to the note (can be repeated).",
    )

    list_parser = subparsers.add_parser("list", help="List stored notes.")
    list_parser.add_argument("--tag", dest="tags", action="append", default=[], help="Filter notes by tag.")
    list_parser.add_argument("--search", help="Full text search string.")
    list_parser.add_argument("--limit", type=int, help="Maximum number of notes to return.")
    list_parser.add_argument(
        "--sort",
        default="-updated_at",
        help="Field to sort by (title, created_at, updated_at). Prefix with '-' for descending order.",
    )

    show_parser = subparsers.add_parser("show", help="Display a single note.")
    show_parser.add_argument("note_id", type=int, help="Identifier of the note to display.")

    update_parser = subparsers.add_parser("update", help="Update an existing note.")
    update_parser.add_argument("note_id", type=int, help="Identifier of the note to update.")
    update_parser.add_argument("--title", help="New title for the note.")
    update_parser.add_argument("--content", help="New body content for the note.")
    update_parser.add_argument("--tag", dest="tags", action="append", help="Replace tags for the note.")

    delete_parser = subparsers.add_parser("delete", help="Delete a note permanently.")
    delete_parser.add_argument("note_id", type=int, help="Identifier of the note to delete.")

    export_parser = subparsers.add_parser("export", help="Export notes as JSON.")
    export_parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="Indent level for the exported JSON document.",
    )

    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    with connect(args.db) as connection:
        service = NotesService(connection)

        try:
            if args.command == "add":
                note = service.create_note(args.title, args.content, tags=args.tags)
                print(render_note(note))
                return 0
            if args.command == "list":
                notes = service.list_notes(tags=args.tags, search=args.search, limit=args.limit, sort=args.sort)
                print(render_table(notes))
                return 0
            if args.command == "show":
                note = service.get_note(args.note_id)
                print(render_note(note))
                return 0
            if args.command == "update":
                note = service.update_note(args.note_id, title=args.title, content=args.content, tags=args.tags)
                print(render_note(note))
                return 0
            if args.command == "delete":
                service.delete_note(args.note_id)
                print(f"Deleted note {args.note_id}.")
                return 0
            if args.command == "export":
                payload = service.export_notes()
                json.dump(payload, sys.stdout, indent=args.indent)
                sys.stdout.write("\n")
                return 0
        except NoteNotFoundError as exc:
            parser.error(str(exc))
        except ValueError as exc:
            parser.error(str(exc))

    return 0


def render_note(note: Note) -> str:
    tags = ", ".join(note.tags) if note.tags else "(no tags)"
    return (
        f"ID: {note.id}\n"
        f"Title: {note.title}\n"
        f"Tags: {tags}\n"
        f"Created: {_format_timestamp(note.created_at)}\n"
        f"Updated: {_format_timestamp(note.updated_at)}\n"
        f"\n{note.content}\n"
    )


def render_table(notes: List[Note]) -> str:
    if not notes:
        return "No notes found."

    headers = ["ID", "Title", "Tags", "Updated"]
    rows = []
    for note in notes:
        rows.append(
            [
                str(note.id),
                note.title,
                ", ".join(note.tags) if note.tags else "-",
                _format_timestamp(note.updated_at),
            ]
        )

    widths = [max(len(row[i]) for row in [headers] + rows) for i in range(len(headers))]
    lines = [" | ".join(cell.ljust(widths[idx]) for idx, cell in enumerate(headers))]
    lines.append("-+-".join("-" * width for width in widths))
    for row in rows:
        lines.append(" | ".join(cell.ljust(widths[idx]) for idx, cell in enumerate(row)))
    return "\n".join(lines)


def _format_timestamp(value: datetime) -> str:
    if value.tzinfo is None:
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return value.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
