"""Module registration, plugin discovery, and lifecycle management."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import inspect
import sys
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any

from nazodesk.config.constants import PLUGIN_ENTRY_POINT_GROUP
from nazodesk.core.exceptions import ModuleError, PluginError
from nazodesk.core.logging_config import get_logger
from nazodesk.plugins.base import BaseModule

if TYPE_CHECKING:
    from nazodesk.core.application import ApplicationContext

logger = get_logger(__name__)


def _instantiate_plugin_object(candidate: Any, source: str) -> BaseModule:
    """Resolve an entry point or factory object into a ``BaseModule`` instance."""
    if isinstance(candidate, BaseModule):
        return candidate
    if (
        inspect.isclass(candidate)
        and issubclass(candidate, BaseModule)
        and not inspect.isabstract(candidate)
    ):
        return candidate()
    if callable(candidate):
        produced = candidate()
        if isinstance(produced, BaseModule):
            return produced
    raise PluginError(
        f"Plugin source '{source}' did not provide a valid BaseModule instance or factory.",
        details={"source": source, "received_type": type(candidate).__name__},
    )


def _extract_module_from_python_module(py_module: ModuleType, source: str) -> BaseModule | None:
    """Extract a ``BaseModule`` instance from a dynamically imported Python module."""
    for factory_name in ("create_plugin", "create_module"):
        factory = getattr(py_module, factory_name, None)
        if callable(factory):
            return _instantiate_plugin_object(factory, f"{source}:{factory_name}")

    for attr_name in ("PLUGIN", "MODULE"):
        attr = getattr(py_module, attr_name, None)
        if attr is not None:
            return _instantiate_plugin_object(attr, f"{source}:{attr_name}")

    for _, obj in inspect.getmembers(py_module, inspect.isclass):
        if (
            obj is not BaseModule
            and issubclass(obj, BaseModule)
            and not inspect.isabstract(obj)
            and obj.__module__ == py_module.__name__
        ):
            return obj()

    return None


class PluginManager:
    """Manages module registration, dynamic plugin discovery, and lifecycle hooks."""

    def __init__(self) -> None:
        self._modules: dict[str, BaseModule] = {}
        self._registered_ids: set[str] = set()
        self._initialized_ids: set[str] = set()

    def register(self, module: BaseModule) -> None:
        """Register a ``BaseModule`` instance."""
        if not isinstance(module, BaseModule):
            raise ModuleError(
                "Registered object must inherit from BaseModule.",
                details={"received_type": type(module).__name__},
            )
        module_id = module.metadata.id.strip()
        if not module_id:
            raise ModuleError("Module metadata.id must not be empty.")
        if module_id in self._modules:
            raise ModuleError(
                f"A module with id '{module_id}' is already registered.",
                details={"module_id": module_id},
            )
        self._modules[module_id] = module
        logger.debug(
            "Registered module '%s' (%s v%s)",
            module_id,
            module.metadata.name,
            module.metadata.version,
        )

    def unregister(self, module_id: str) -> BaseModule | None:
        """Unregister and return the module matching ``module_id``, if present."""
        self._registered_ids.discard(module_id)
        self._initialized_ids.discard(module_id)
        return self._modules.pop(module_id, None)

    def get(self, module_id: str) -> BaseModule | None:
        """Look up a registered module by its unique ID."""
        return self._modules.get(module_id)

    def list_modules(self) -> list[BaseModule]:
        """Return all registered modules ordered by ``(metadata.order, metadata.name)``."""
        return sorted(
            self._modules.values(),
            key=lambda mod: (mod.metadata.order, mod.metadata.name.lower()),
        )

    def discover_entry_points(
        self,
        group: str = PLUGIN_ENTRY_POINT_GROUP,
        *,
        strict: bool = False,
    ) -> list[BaseModule]:
        """Discover and register installed third-party plugins via package entry points."""
        discovered: list[BaseModule] = []
        entry_points = importlib.metadata.entry_points().select(group=group)

        for ep in entry_points:
            try:
                loaded = ep.load()
                plugin = _instantiate_plugin_object(loaded, f"entry_point:{group}:{ep.name}")
                self.register(plugin)
                discovered.append(plugin)
                logger.info("Loaded entry-point plugin '%s' (%s)", plugin.metadata.id, ep.name)
            except Exception as exc:
                if strict:
                    if isinstance(exc, PluginError):
                        raise
                    raise PluginError(
                        f"Failed to load entry-point plugin '{ep.name}'.",
                        details={"entry_point": ep.name, "error": str(exc)},
                    ) from exc
                logger.warning("Skipping invalid entry-point plugin '%s': %s", ep.name, exc)

        return discovered

    def discover_directory(
        self,
        directory: Path,
        *,
        strict: bool = False,
    ) -> list[BaseModule]:
        """Discover and register Python plugin files or packages inside ``directory``."""
        discovered: list[BaseModule] = []
        if not directory.is_dir():
            logger.debug("Plugin directory does not exist, skipping discovery: %s", directory)
            return discovered

        candidates: list[tuple[str, Path]] = []
        for entry in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
            if entry.name.startswith("_") or entry.name.startswith("."):
                continue
            if entry.is_file() and entry.suffix == ".py":
                candidates.append((entry.stem, entry))
            elif entry.is_dir() and (entry / "__init__.py").is_file():
                candidates.append((entry.name, entry / "__init__.py"))

        for name, file_path in candidates:
            module_name = f"nazodesk_external_plugins.{name}"
            try:
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec is None or spec.loader is None:
                    raise PluginError(f"Could not create module spec for '{file_path}'.")
                py_module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = py_module
                spec.loader.exec_module(py_module)

                plugin = _extract_module_from_python_module(py_module, str(file_path))
                if plugin is None:
                    logger.debug("No BaseModule plugin found in %s", file_path)
                    continue

                self.register(plugin)
                discovered.append(plugin)
                logger.info("Loaded directory plugin '%s' from %s", plugin.metadata.id, file_path)
            except Exception as exc:
                sys.modules.pop(module_name, None)
                if strict:
                    if isinstance(exc, PluginError):
                        raise
                    raise PluginError(
                        f"Failed to load plugin from '{file_path}'.",
                        details={"path": str(file_path), "error": str(exc)},
                    ) from exc
                logger.warning("Skipping failed directory plugin '%s': %s", file_path, exc)

        return discovered

    def notify_registered(self, context: ApplicationContext) -> None:
        """Invoke ``on_register`` on all registered modules not yet notified."""
        for module in self.list_modules():
            module_id = module.metadata.id
            if module_id in self._registered_ids:
                continue
            try:
                module.on_register(context)
                self._registered_ids.add(module_id)
            except Exception as exc:
                raise ModuleError(
                    f"Module '{module_id}' failed during on_register.",
                    details={"module_id": module_id, "error": str(exc)},
                ) from exc

    def initialize_all(self, context: ApplicationContext) -> None:
        """Invoke ``on_initialize`` on all registered modules not yet initialized."""
        for module in self.list_modules():
            module_id = module.metadata.id
            if module_id in self._initialized_ids:
                continue
            try:
                module.on_initialize(context)
                self._initialized_ids.add(module_id)
                logger.info("Initialized module '%s' v%s", module_id, module.metadata.version)
            except Exception as exc:
                raise ModuleError(
                    f"Module '{module_id}' failed during on_initialize.",
                    details={"module_id": module_id, "error": str(exc)},
                ) from exc

    def shutdown_all(self, context: ApplicationContext) -> None:
        """Invoke ``on_shutdown`` on initialized modules in reverse registration order."""
        for module in reversed(self.list_modules()):
            module_id = module.metadata.id
            if module_id not in self._initialized_ids:
                continue
            try:
                module.on_shutdown(context)
            except Exception as exc:
                logger.exception("Module '%s' raised an error during shutdown: %s", module_id, exc)
            finally:
                self._initialized_ids.discard(module_id)
