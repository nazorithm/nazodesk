"""Core module and plugin interfaces for Nazodesk."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

    from nazodesk.core.application import ApplicationContext
    from nazodesk.ui.windows.main_window import MainWindow


@dataclass(frozen=True)
class ModuleMetadata:
    """Immutable descriptor identifying a Nazodesk module or plugin."""

    id: str
    name: str
    version: str = "0.1.0"
    description: str = ""
    author: str = ""
    category: str = "General"
    order: int = 100


class BaseModule(ABC):
    """Abstract base class for application modules and external plugins.

    Developers implement domain-specific features by subclassing ``BaseModule``
    and registering instances via :class:`~nazodesk.plugins.manager.PluginManager`,
    passing them to :func:`~nazodesk.core.application.create_application`, or
    exposing them through Python entry points (``nazodesk.plugins``).
    """

    @property
    @abstractmethod
    def metadata(self) -> ModuleMetadata:
        """Return metadata describing this module."""

    def on_register(self, context: ApplicationContext) -> None:  # noqa: B027
        """Called immediately when the module is attached to the application context.

        Import SQLAlchemy ORM models here so they are registered on
        ``Base.metadata`` before ``database.initialize()`` runs.
        """

    def on_initialize(self, context: ApplicationContext) -> None:  # noqa: B027
        """Called after core infrastructure and the database have been initialized."""

    def create_widget(
        self,
        context: ApplicationContext,
        parent: QWidget | None = None,
    ) -> QWidget | None:
        """Return the primary Qt widget for this module, or ``None`` for headless plugins."""
        return None

    def register_menu_actions(  # noqa: B027
        self,
        window: MainWindow,
        context: ApplicationContext,
    ) -> None:
        """Optional hook to attach custom actions or submenus to ``MainWindow``."""

    def on_shutdown(self, context: ApplicationContext) -> None:  # noqa: B027
        """Called when the application shuts down so the module can release resources."""


# Convenience aliases for developers who prefer plugin terminology.
PluginMetadata = ModuleMetadata
BasePlugin = BaseModule
