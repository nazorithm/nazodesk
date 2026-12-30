"""PySide6 UI and background worker tests executed with pytest-qt."""

from __future__ import annotations

from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

from nazodesk.cli import build_parser
from nazodesk.config.constants import APP_NAME, ORG_NAME
from nazodesk.config.settings import Settings
from nazodesk.core.application import create_application, create_main_window
from nazodesk.modules.example import ExampleNotesModule, NotesWidget
from nazodesk.ui.windows.main_window import OVERVIEW_VIEW_ID, MainWindow, RuntimeStatus
from nazodesk.workers import WorkerManager


@pytest.mark.ui
def test_application_bootstrap_and_main_window(qtbot: Any, test_settings: Settings) -> None:
    qt_app, context = create_application([], settings=test_settings)
    try:
        assert isinstance(qt_app, QApplication)
        assert qt_app.applicationName() == APP_NAME
        assert qt_app.organizationName() == ORG_NAME
        assert "background-color: #F5F7FA" in qt_app.styleSheet()

        window = create_main_window(context)
        qtbot.addWidget(window)
        window.show()

        assert window.isVisible()
        assert window.windowTitle() == f"{APP_NAME} — {ORG_NAME}"
        assert window.statusBar().currentMessage() == f"Ready • {ORG_NAME}"
        assert window.active_view_id == OVERVIEW_VIEW_ID
        assert window.registered_view_ids == [OVERVIEW_VIEW_ID]
    finally:
        context.shutdown()


@pytest.mark.ui
def test_main_window_mounts_example_module_and_persists_notes(
    qtbot: Any,
    test_settings: Settings,
) -> None:
    _, context = create_application(
        [],
        settings=test_settings,
        modules=[ExampleNotesModule()],
    )
    try:
        window = create_main_window(context)
        qtbot.addWidget(window)
        window.show()

        module_id = "nazodesk.example_notes"
        assert module_id in window.registered_view_ids

        window.activate_view(module_id)
        assert window.active_view_id == module_id

        notes_widget = window.findChild(NotesWidget)
        assert notes_widget is not None

        notes_widget._title_input.setText("First Framework Note")
        notes_widget._body_input.setPlainText("Saved via ExampleNotesModule.")
        notes_widget._add_button.click()

        assert notes_widget._notes_list.count() == 1
        assert "First Framework Note" in notes_widget._notes_list.item(0).text()

        notes_widget._notes_list.setCurrentRow(0)
        notes_widget._delete_button.click()
        assert notes_widget._notes_list.count() == 0
    finally:
        context.shutdown()


@pytest.mark.ui
def test_main_window_decoupled_status_rendering(qtbot: Any) -> None:
    status = RuntimeStatus(
        app_name="Custom App",
        org_name="Custom Org",
        app_version="1.2.3",
        environment="testing",
        database_connected=True,
        database_backend="sqlite",
        module_count=2,
    )
    window = MainWindow(status)
    qtbot.addWidget(window)
    window.show()

    assert window.windowTitle() == "Custom App — Custom Org"
    assert window.minimumWidth() == 960
    assert window.minimumHeight() == 640
    assert window.centralWidget() is not None


@pytest.mark.ui
def test_worker_manager_executes_background_task(qtbot: Any) -> None:
    manager = WorkerManager()
    results: list[int] = []
    errors: list[Exception] = []
    done_flags: list[bool] = []

    manager.submit(
        lambda x, y: x + y,
        19,
        23,
        on_result=results.append,
        on_finished=lambda: done_flags.append(True),
    )
    qtbot.waitUntil(lambda: len(done_flags) == 1, timeout=5000)
    assert results == [42]

    def _boom() -> None:
        raise ValueError("worker failure")

    manager.submit(
        _boom,
        on_error=errors.append,
        on_finished=lambda: done_flags.append(True),
    )
    qtbot.waitUntil(lambda: len(done_flags) == 2, timeout=5000)
    assert len(errors) == 1
    assert isinstance(errors[0], ValueError)


@pytest.mark.unit
def test_cli_parser_flags() -> None:
    parser = build_parser()
    args = parser.parse_args(["--no-example", "--no-plugins"])
    assert args.no_example is True
    assert args.no_plugins is True
