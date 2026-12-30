"""Primary desktop application window (presentation layer only)."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from nazodesk.config.constants import (
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
)
from nazodesk.ui.dialogs.about_dialog import show_about_dialog
from nazodesk.ui.widgets.cards import InfoCard

OVERVIEW_VIEW_ID = "core.overview"


@dataclass(frozen=True)
class RuntimeStatus:
    """Presentation DTO carrying high-level application metadata to the UI."""

    app_name: str
    org_name: str
    app_version: str
    environment: str
    database_connected: bool
    database_backend: str
    module_count: int = 0


@dataclass(frozen=True)
class _ViewEntry:
    """Internal metadata for a workspace view mounted in MainWindow."""

    view_id: str
    title: str
    subtitle: str
    widget: QWidget
    nav_button: QPushButton


class MainWindow(QMainWindow):
    """Generic, extensible main window shell for Nazodesk desktop applications."""

    def __init__(self, status: RuntimeStatus, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._status = status
        self._views: dict[str, _ViewEntry] = {}
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)

        self.setWindowTitle(f"{status.app_name} — {status.org_name}")
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)

        self._build_menu_bar()
        self._build_central_workspace()
        self._build_status_bar()
        self.activate_view(OVERVIEW_VIEW_ID)

    @property
    def runtime_status(self) -> RuntimeStatus:
        """Return the RuntimeStatus DTO supplied to this window."""
        return self._status

    @property
    def registered_view_ids(self) -> list[str]:
        """Return all registered workspace view IDs in registration order."""
        return list(self._views.keys())

    @property
    def active_view_id(self) -> str | None:
        """Return the ID of the currently displayed workspace view."""
        current = self._stack.currentWidget()
        for view_id, entry in self._views.items():
            if entry.widget is current:
                return view_id
        return None

    def _build_menu_bar(self) -> None:
        menu_bar = self.menuBar()

        self._file_menu = menu_bar.addMenu("&File")
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        self._file_menu.addAction(exit_action)

        self._modules_menu = menu_bar.addMenu("&Modules")

        self._help_menu = menu_bar.addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about_dialog)
        self._help_menu.addAction(about_action)

    def _build_central_workspace(self) -> None:
        root = QWidget(self)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Left navigation rail populated dynamically with registered modules
        sidebar = QFrame(root)
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 20, 18, 20)
        sidebar_layout.setSpacing(6)

        brand_title = QLabel(self._status.app_name, sidebar)
        brand_title.setObjectName("brandTitle")
        brand_subtitle = QLabel(f"by {self._status.org_name}", sidebar)
        brand_subtitle.setObjectName("brandSubtitle")

        section_label = QLabel("NAVIGATION", sidebar)
        section_label.setObjectName("sidebarSectionLabel")

        self._nav_container = QWidget(sidebar)
        self._nav_layout = QVBoxLayout(self._nav_container)
        self._nav_layout.setContentsMargins(0, 0, 0, 0)
        self._nav_layout.setSpacing(4)

        self._empty_modules_hint = QLabel(
            "No custom modules registered yet.\n\n"
            "Register a BaseModule subclass or drop a plugin into the plugins "
            "directory to extend this workspace.",
            sidebar,
        )
        self._empty_modules_hint.setObjectName("sidebarHint")
        self._empty_modules_hint.setWordWrap(True)

        sidebar_layout.addWidget(brand_title)
        sidebar_layout.addWidget(brand_subtitle)
        sidebar_layout.addSpacing(12)
        sidebar_layout.addWidget(section_label)
        sidebar_layout.addWidget(self._nav_container)
        sidebar_layout.addSpacing(8)
        sidebar_layout.addWidget(self._empty_modules_hint)
        sidebar_layout.addStretch(1)

        # Right workspace area
        content_container = QWidget(root)
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        header = QFrame(content_container)
        header.setObjectName("headerBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(28, 18, 28, 18)

        header_text_col = QVBoxLayout()
        header_text_col.setSpacing(2)
        self._page_title = QLabel("Workspace Overview", header)
        self._page_title.setObjectName("pageTitle")
        self._page_subtitle = QLabel(
            f"{self._status.app_name} v{self._status.app_version} • "
            f"{self._status.environment.title()} Mode",
            header,
        )
        self._page_subtitle.setObjectName("pageSubtitle")
        header_text_col.addWidget(self._page_title)
        header_text_col.addWidget(self._page_subtitle)

        badge = QLabel(
            "Database Connected" if self._status.database_connected else "Database Offline",
            header,
        )
        badge.setObjectName(
            "statusBadgeOk" if self._status.database_connected else "statusBadgeWarn"
        )
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addLayout(header_text_col)
        header_layout.addStretch(1)
        header_layout.addWidget(badge)

        self._stack = QStackedWidget(content_container)
        overview_widget = self._create_overview_widget()
        self.register_module_view(
            OVERVIEW_VIEW_ID,
            "Overview",
            overview_widget,
            subtitle=(
                f"{self._status.app_name} v{self._status.app_version} • "
                f"{self._status.environment.title()} Mode"
            ),
            is_core_view=True,
        )

        content_layout.addWidget(header)
        content_layout.addWidget(self._stack, 1)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content_container, 1)

        self.setCentralWidget(root)

    def _create_overview_widget(self) -> QWidget:
        body = QWidget(self)
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(28, 24, 28, 24)
        body_layout.setSpacing(16)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)

        cards_row.addWidget(
            InfoCard(
                "Desktop UI Layer",
                "PySide6 (Qt 6) application shell configured with a customizable QSS theme.",
                body,
            )
        )
        cards_row.addWidget(
            InfoCard(
                "Database Engine",
                f"SQLAlchemy 2.x & Alembic ready ({self._status.database_backend}).",
                body,
            )
        )
        self._modules_card = InfoCard(
            "Modular Plugin Engine",
            self._format_modules_card_text(self._status.module_count),
            body,
        )
        cards_row.addWidget(self._modules_card)

        body_layout.addLayout(cards_row)
        body_layout.addStretch(1)
        return body

    @staticmethod
    def _format_modules_card_text(module_count: int) -> str:
        if module_count == 0:
            return "Extensible module & plugin system ready. No external modules loaded."
        noun = "module" if module_count == 1 else "modules"
        return f"{module_count} active {noun} loaded into the workspace."

    def register_module_view(
        self,
        view_id: str,
        title: str,
        widget: QWidget,
        *,
        subtitle: str = "",
        is_core_view: bool = False,
    ) -> None:
        """Mount a module widget into the workspace stack and add a sidebar navigation item."""
        if view_id in self._views:
            raise ValueError(f"A workspace view with id '{view_id}' is already registered.")

        button = QPushButton(title, self._nav_container)
        button.setObjectName("navButton")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda _checked=False, vid=view_id: self.activate_view(vid))

        self._nav_group.addButton(button)
        self._nav_layout.addWidget(button)
        self._stack.addWidget(widget)

        resolved_subtitle = subtitle or (
            f"{self._status.app_name} v{self._status.app_version} • {title}"
        )
        self._views[view_id] = _ViewEntry(
            view_id=view_id,
            title=title,
            subtitle=resolved_subtitle,
            widget=widget,
            nav_button=button,
        )

        if not is_core_view:
            self._empty_modules_hint.hide()
            custom_count = len([vid for vid in self._views if vid != OVERVIEW_VIEW_ID])
            self._modules_card.set_description(
                self._format_modules_card_text(max(custom_count, self._status.module_count))
            )

            nav_action = QAction(title, self)
            nav_action.triggered.connect(
                lambda _checked=False, vid=view_id: self.activate_view(vid)
            )
            self._modules_menu.addAction(nav_action)

    def activate_view(self, view_id: str) -> None:
        """Switch the active workspace view to ``view_id``."""
        if view_id not in self._views:
            raise KeyError(f"Unknown workspace view id '{view_id}'.")

        entry = self._views[view_id]
        self._stack.setCurrentWidget(entry.widget)
        entry.nav_button.setChecked(True)
        self._page_title.setText(entry.title)
        self._page_subtitle.setText(entry.subtitle)

    def _build_status_bar(self) -> None:
        status_bar = QStatusBar(self)
        self.setStatusBar(status_bar)

        db_state = "Connected" if self._status.database_connected else "Disconnected"
        status_bar.showMessage(f"Ready • {self._status.org_name}")

        right_label = QLabel(
            f"DB: {self._status.database_backend} ({db_state})  |  v{self._status.app_version}",
            self,
        )
        status_bar.addPermanentWidget(right_label)

    def _show_about_dialog(self) -> None:
        show_about_dialog(
            self,
            app_name=self._status.app_name,
            app_version=self._status.app_version,
            org_name=self._status.org_name,
        )
