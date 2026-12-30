"""Reusable card widgets for Nazodesk workspaces."""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget


class InfoCard(QFrame):
    """Styled surface card displaying a title and descriptive body text."""

    def __init__(
        self,
        title: str,
        description: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(8)

        self._title_label = QLabel(title, self)
        self._title_label.setObjectName("cardTitle")
        self._body_label = QLabel(description, self)
        self._body_label.setObjectName("cardBody")
        self._body_label.setWordWrap(True)

        layout.addWidget(self._title_label)
        layout.addWidget(self._body_label)
        layout.addStretch(1)

    def set_description(self, description: str) -> None:
        """Update the body text displayed inside the card."""
        self._body_label.setText(description)
