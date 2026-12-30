"""Repository for the reference Example Notes module."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from nazodesk.modules.example.models import Note
from nazodesk.repositories.base import BaseRepository


class NoteRepository(BaseRepository[Note]):
    """Data access repository for ``Note`` records."""

    def __init__(self, session: Session) -> None:
        super().__init__(session, Note)

    def list_recent(self) -> list[Note]:
        """Return all notes ordered from newest to oldest."""
        stmt = select(Note).order_by(Note.id.desc())
        return list(self.session.scalars(stmt).all())
