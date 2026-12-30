"""Service layer for the reference Example Notes module."""

from __future__ import annotations

from nazodesk.core.exceptions import ValidationError
from nazodesk.modules.example.models import Note
from nazodesk.modules.example.repository import NoteRepository
from nazodesk.services.base import BaseService


class NoteService(BaseService):
    """Domain-neutral CRUD service demonstrating repository + transaction usage."""

    def list_notes(self) -> list[Note]:
        """Return all saved notes ordered from newest to oldest."""
        with self.database.session_scope() as session:
            return NoteRepository(session).list_recent()

    def create_note(self, title: str, body: str = "") -> Note:
        """Validate and persist a new note."""
        clean_title = title.strip()
        if not clean_title:
            raise ValidationError("Note title must not be empty.")

        with self.database.session_scope() as session:
            repo = NoteRepository(session)
            note = Note(title=clean_title, body=body.strip())
            repo.add(note)
            return note

    def delete_note(self, note_id: int) -> bool:
        """Delete a note by ID; return ``True`` if deleted or ``False`` if not found."""
        with self.database.session_scope() as session:
            repo = NoteRepository(session)
            note = repo.get_by_id(note_id)
            if note is None:
                return False
            repo.delete(note)
            return True
