"""Reference example module demonstrating how to extend Nazodesk."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nazodesk._version import __version__
from nazodesk.modules.example.service import NoteService
from nazodesk.modules.example.widget import NotesWidget
from nazodesk.plugins.base import BaseModule, ModuleMetadata

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

    from nazodesk.core.application import ApplicationContext


class ExampleNotesModule(BaseModule):
    """Domain-neutral example module backed by SQLAlchemy and PySide6."""

    def __init__(self) -> None:
        self._metadata = ModuleMetadata(
            id="nazodesk.example_notes",
            name="Example Notes",
            version=__version__,
            description="Reference module demonstrating Nazodesk's layered architecture.",
            author="Nazorithm",
            category="Examples",
            order=10,
        )

    @property
    def metadata(self) -> ModuleMetadata:
        """Return metadata for the Example Notes module."""
        return self._metadata

    def on_register(self, context: ApplicationContext) -> None:
        """Register the ``Note`` ORM model on ``Base.metadata`` before DB initialization."""
        import nazodesk.modules.example.models  # noqa: F401

    def create_widget(
        self,
        context: ApplicationContext,
        parent: QWidget | None = None,
    ) -> QWidget:
        """Create and return the Notes workspace widget."""
        service = NoteService(context.database, logger=context.logger)
        return NotesWidget(service, parent=parent)
