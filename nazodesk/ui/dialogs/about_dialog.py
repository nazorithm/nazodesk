"""Standard About dialog helper."""

from __future__ import annotations

from PySide6.QtWidgets import QMessageBox, QWidget


def show_about_dialog(
    parent: QWidget,
    *,
    app_name: str,
    app_version: str,
    org_name: str,
    description: str = "Built with the Nazodesk desktop application framework.",
) -> None:
    """Display an About message box for the running application."""
    QMessageBox.about(
        parent,
        f"About {app_name}",
        f"<b>{app_name}</b><br>"
        f"Version {app_version}<br><br>"
        f"{description}<br><br>"
        f"Developed by {org_name}.",
    )
