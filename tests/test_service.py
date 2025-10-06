"""Tests for the :mod:`note_taker.service` module."""
from __future__ import annotations

import pytest

from note_taker.database import connect
from note_taker.service import NoteNotFoundError, NotesService


@pytest.fixture
def db_connection(tmp_path):
    db_path = tmp_path / "notes.db"
    with connect(db_path) as connection:
        yield connection


@pytest.fixture
def service(db_connection):
    return NotesService(db_connection)


def test_create_and_get_note(service):
    note = service.create_note("Shopping list", "Eggs, bread", tags=["groceries"])
    fetched = service.get_note(note.id)
    assert fetched.title == "Shopping list"
    assert fetched.tags == ["groceries"]
    assert fetched.content == "Eggs, bread"


def test_list_notes_can_filter_by_tag(service):
    service.create_note("Personal", "Read a book", tags=["life"])
    service.create_note("Work", "Write documentation", tags=["work", "writing"])

    work_notes = service.list_notes(tags=["work"])
    assert len(work_notes) == 1
    assert work_notes[0].title == "Work"


def test_update_note_overwrites_fields(service):
    note = service.create_note("Idea", "Build a note app", tags=["ideas"])
    updated = service.update_note(note.id, title="New idea", tags=["projects"])

    assert updated.title == "New idea"
    assert updated.tags == ["projects"]
    assert updated.content == "Build a note app"


def test_delete_note_removes_record(service):
    note = service.create_note("Temporary", "To be deleted")
    service.delete_note(note.id)
    with pytest.raises(NoteNotFoundError):
        service.get_note(note.id)


def test_search_notes_matches_title_and_content(service):
    service.create_note("Meeting notes", "Discuss release timeline", tags=["work"])
    service.create_note("Recipes", "Pancakes with berries", tags=["cooking"])

    results = service.list_notes(search="release")
    assert len(results) == 1
    assert results[0].title == "Meeting notes"
