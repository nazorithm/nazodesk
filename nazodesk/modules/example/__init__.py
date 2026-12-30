"""Reference Example Notes module for Nazodesk."""

from nazodesk.modules.example.models import Note
from nazodesk.modules.example.module import ExampleNotesModule
from nazodesk.modules.example.repository import NoteRepository
from nazodesk.modules.example.service import NoteService
from nazodesk.modules.example.widget import NotesWidget

__all__ = [
    "ExampleNotesModule",
    "Note",
    "NoteRepository",
    "NoteService",
    "NotesWidget",
]
