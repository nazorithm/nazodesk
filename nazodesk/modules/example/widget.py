"""Qt UI widget for the reference Example Notes module."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from nazodesk.core.exceptions import ValidationError
from nazodesk.modules.example.service import NoteService


class NotesWidget(QWidget):
    """Interactive workspace widget demonstrating database-backed module UI."""

    def __init__(self, service: NoteService, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._service = service

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(28, 24, 28, 24)
        root_layout.setSpacing(16)

        # Composer card
        composer_card = QFrame(self)
        composer_card.setObjectName("card")
        composer_layout = QVBoxLayout(composer_card)
        composer_layout.setContentsMargins(20, 18, 20, 18)
        composer_layout.setSpacing(10)

        composer_title = QLabel("Quick Notes (Example Module)", composer_card)
        composer_title.setObjectName("cardTitle")
        composer_hint = QLabel(
            "This reference module demonstrates Nazodesk's layered architecture: "
            "Model -> Repository -> Service -> PySide6 Widget.",
            composer_card,
        )
        composer_hint.setObjectName("cardBody")
        composer_hint.setWordWrap(True)

        self._title_input = QLineEdit(composer_card)
        self._title_input.setPlaceholderText("Enter a note title...")

        self._body_input = QTextEdit(composer_card)
        self._body_input.setPlaceholderText("Optional details...")
        self._body_input.setFixedHeight(72)

        actions_row = QHBoxLayout()
        self._feedback_label = QLabel("", composer_card)
        self._feedback_label.setObjectName("cardBody")

        self._add_button = QPushButton("Save Note", composer_card)
        self._add_button.clicked.connect(self._handle_add_note)

        self._delete_button = QPushButton("Delete Selected", composer_card)
        self._delete_button.setObjectName("secondaryButton")
        self._delete_button.clicked.connect(self._handle_delete_selected)

        actions_row.addWidget(self._feedback_label, 1)
        actions_row.addWidget(self._delete_button)
        actions_row.addWidget(self._add_button)

        composer_layout.addWidget(composer_title)
        composer_layout.addWidget(composer_hint)
        composer_layout.addWidget(self._title_input)
        composer_layout.addWidget(self._body_input)
        composer_layout.addLayout(actions_row)

        # Saved notes list card
        list_card = QFrame(self)
        list_card.setObjectName("card")
        list_layout = QVBoxLayout(list_card)
        list_layout.setContentsMargins(20, 18, 20, 18)
        list_layout.setSpacing(10)

        list_title = QLabel("Saved Notes", list_card)
        list_title.setObjectName("cardTitle")

        self._notes_list = QListWidget(list_card)
        list_layout.addWidget(list_title)
        list_layout.addWidget(self._notes_list, 1)

        root_layout.addWidget(composer_card)
        root_layout.addWidget(list_card, 1)

        self.refresh_notes()

    def refresh_notes(self) -> None:
        """Reload notes from the database into the list widget."""
        self._notes_list.clear()
        notes = self._service.list_notes()
        for note in notes:
            label = f"{note.title} — {note.body}" if note.body else note.title
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, note.id)
            self._notes_list.addItem(item)

        self._delete_button.setEnabled(self._notes_list.count() > 0)

    def _handle_add_note(self) -> None:
        try:
            self._service.create_note(
                self._title_input.text(),
                self._body_input.toPlainText(),
            )
        except ValidationError as exc:
            self._feedback_label.setText(exc.message)
            return

        self._title_input.clear()
        self._body_input.clear()
        self._feedback_label.setText("Note saved.")
        self.refresh_notes()

    def _handle_delete_selected(self) -> None:
        current = self._notes_list.currentItem()
        if current is None:
            self._feedback_label.setText("Select a note to delete.")
            return

        note_id = current.data(Qt.ItemDataRole.UserRole)
        if isinstance(note_id, int) and self._service.delete_note(note_id):
            self._feedback_label.setText("Note deleted.")
            self.refresh_notes()
