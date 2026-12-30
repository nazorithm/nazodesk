"""Unit tests for the Nazodesk module and plugin architecture."""

from __future__ import annotations

import importlib.metadata
from pathlib import Path
from typing import Any

import pytest

from nazodesk.config.settings import Settings
from nazodesk.core.application import ApplicationContext
from nazodesk.core.database import DatabaseManager
from nazodesk.core.exceptions import ModuleError, PluginError
from nazodesk.core.logging_config import get_logger
from nazodesk.plugins import BaseModule, BasePlugin, ModuleMetadata, PluginManager


class _DummyModule(BaseModule):
    def __init__(
        self,
        module_id: str,
        name: str,
        *,
        order: int = 100,
        events: list[str] | None = None,
        fail_on_shutdown: bool = False,
    ) -> None:
        self._meta = ModuleMetadata(id=module_id, name=name, order=order)
        self._events = events if events is not None else []
        self._fail_on_shutdown = fail_on_shutdown

    @property
    def metadata(self) -> ModuleMetadata:
        return self._meta

    def on_register(self, context: ApplicationContext) -> None:
        self._events.append(f"register:{self._meta.id}")

    def on_initialize(self, context: ApplicationContext) -> None:
        self._events.append(f"init:{self._meta.id}")

    def on_shutdown(self, context: ApplicationContext) -> None:
        self._events.append(f"shutdown:{self._meta.id}")
        if self._fail_on_shutdown:
            raise RuntimeError("Simulated shutdown error")


def _make_context(test_settings: Settings, db_manager: DatabaseManager) -> ApplicationContext:
    return ApplicationContext(
        settings=test_settings,
        logger=get_logger("test.plugins"),
        database=db_manager,
    )


@pytest.mark.unit
def test_plugin_registration_ordering_and_duplicates() -> None:
    manager = PluginManager()
    mod_b = _DummyModule("mod.b", "Beta", order=20)
    mod_a = _DummyModule("mod.a", "Alpha", order=10)
    mod_c = _DummyModule("mod.c", "Charlie", order=20)

    manager.register(mod_b)
    manager.register(mod_c)
    manager.register(mod_a)

    assert [m.metadata.id for m in manager.list_modules()] == ["mod.a", "mod.b", "mod.c"]
    assert manager.get("mod.b") is mod_b

    with pytest.raises(ModuleError):
        manager.register(_DummyModule("mod.a", "Duplicate"))

    with pytest.raises(ModuleError):
        manager.register(_DummyModule("   ", "Empty ID"))

    removed = manager.unregister("mod.b")
    assert removed is mod_b
    assert manager.get("mod.b") is None


@pytest.mark.unit
def test_plugin_lifecycle_and_shutdown_isolation(
    test_settings: Settings,
    db_manager: DatabaseManager,
) -> None:
    events: list[str] = []
    manager = PluginManager()
    manager.register(_DummyModule("first", "First", order=1, events=events))
    manager.register(
        _DummyModule("second", "Second", order=2, events=events, fail_on_shutdown=True)
    )

    context = _make_context(test_settings, db_manager)
    manager.notify_registered(context)
    manager.initialize_all(context)
    # Calling again is idempotent
    manager.notify_registered(context)
    manager.initialize_all(context)
    manager.shutdown_all(context)

    assert events == [
        "register:first",
        "register:second",
        "init:first",
        "init:second",
        "shutdown:second",
        "shutdown:first",
    ]


@pytest.mark.unit
def test_discover_directory_plugins(tmp_path: Path) -> None:
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()

    # Ignored private file
    (plugins_dir / "_helper.py").write_text("VALUE = 1\n", encoding="utf-8")

    # Factory-based drop-in plugin
    (plugins_dir / "alpha_plugin.py").write_text(
        """
from nazodesk.plugins import BasePlugin, PluginMetadata

class AlphaPlugin(BasePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(id="ext.alpha", name="Alpha Plugin", order=5)

def create_plugin() -> BasePlugin:
    return AlphaPlugin()
""",
        encoding="utf-8",
    )

    # Subclass-based package plugin
    pkg_dir = plugins_dir / "beta_pkg"
    pkg_dir.mkdir()
    (pkg_dir / "__init__.py").write_text(
        """
from nazodesk.plugins import BaseModule, ModuleMetadata

class BetaPlugin(BaseModule):
    @property
    def metadata(self) -> ModuleMetadata:
        return ModuleMetadata(id="ext.beta", name="Beta Plugin", order=15)
""",
        encoding="utf-8",
    )

    manager = PluginManager()
    discovered = manager.discover_directory(plugins_dir, strict=True)
    assert [p.metadata.id for p in discovered] == ["ext.alpha", "ext.beta"]
    assert isinstance(discovered[0], BasePlugin)


@pytest.mark.unit
def test_discover_directory_handles_broken_plugin(tmp_path: Path) -> None:
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "broken_plugin.py").write_text("raise RuntimeError('boom')\n", encoding="utf-8")

    manager = PluginManager()
    assert manager.discover_directory(plugins_dir, strict=False) == []

    with pytest.raises(PluginError):
        manager.discover_directory(plugins_dir, strict=True)


@pytest.mark.unit
def test_discover_entry_points(monkeypatch: pytest.MonkeyPatch) -> None:
    class _FakeEntryPoint:
        name = "sample_ep"

        def load(self) -> Any:
            return lambda: _DummyModule("ep.sample", "EntryPoint Sample")

    class _FakeEntryPoints:
        def select(self, *, group: str) -> list[Any]:
            return [_FakeEntryPoint()] if group == "nazodesk.plugins" else []

    monkeypatch.setattr(importlib.metadata, "entry_points", lambda: _FakeEntryPoints())

    manager = PluginManager()
    discovered = manager.discover_entry_points(strict=True)
    assert len(discovered) == 1
    assert discovered[0].metadata.id == "ep.sample"
