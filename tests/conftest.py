"""Shared pytest fixtures for unit, integration, and UI tests."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

# Ensure headless Qt execution during automated test runs unless overridden
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from nazodesk.config.settings import Settings
from nazodesk.core.database import DatabaseManager


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    """Return isolated Settings pointing to temporary directories."""
    db_file = tmp_path / "test_nazodesk.db"
    settings = Settings(
        base_dir=tmp_path,
        environment="testing",
        debug=True,
        database_path=db_file,
        database_url=None,
        log_dir=tmp_path / "logs",
        backup_dir=tmp_path / "backups",
        plugins_dir=tmp_path / "plugins",
        log_level="DEBUG",
    )
    settings.ensure_runtime_directories()
    return settings


@pytest.fixture
def db_manager(test_settings: Settings) -> Iterator[DatabaseManager]:
    """Provide an initialized temporary SQLite DatabaseManager."""
    manager = DatabaseManager.from_settings(test_settings)
    manager.initialize()
    try:
        yield manager
    finally:
        manager.dispose()
