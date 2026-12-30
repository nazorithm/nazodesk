"""Desktop UI components package (windows, widgets, dialogs, styles)."""

from nazodesk.ui.dialogs import show_about_dialog
from nazodesk.ui.styles import LIGHT_THEME_QSS, load_stylesheet_text
from nazodesk.ui.widgets import InfoCard
from nazodesk.ui.windows import OVERVIEW_VIEW_ID, MainWindow, RuntimeStatus

__all__ = [
    "InfoCard",
    "LIGHT_THEME_QSS",
    "MainWindow",
    "OVERVIEW_VIEW_ID",
    "RuntimeStatus",
    "load_stylesheet_text",
    "show_about_dialog",
]
