"""Modular desktop application bootstrapper and lifecycle manager."""

from __future__ import annotations

import logging
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field

from PySide6.QtWidgets import QApplication
from sqlalchemy.engine import make_url

from nazodesk.config.constants import LIGHT_THEME_QSS, ORG_DOMAIN
from nazodesk.config.settings import Settings, get_settings
from nazodesk.core.database import DatabaseManager
from nazodesk.core.logging_config import configure_logging
from nazodesk.plugins.base import BaseModule
from nazodesk.plugins.manager import PluginManager
from nazodesk.ui.windows.main_window import MainWindow, RuntimeStatus
from nazodesk.workers.base import WorkerManager


@dataclass
class ApplicationContext:
    """Holds initialized core infrastructure services for a running Nazodesk app."""

    settings: Settings
    logger: logging.Logger
    database: DatabaseManager
    plugins: PluginManager = field(default_factory=PluginManager)
    workers: WorkerManager = field(default_factory=WorkerManager)
    _is_shutdown: bool = field(default=False, init=False, repr=False)

    def shutdown(self) -> None:
        """Release plugin, worker, and database resources cleanly on application exit."""
        if self._is_shutdown:
            return
        self._is_shutdown = True
        self.logger.info("Shutting down %s.", self.settings.app_name)
        self.plugins.shutdown_all(self)
        self.workers.wait_for_done(2000)
        self.database.dispose()


def _load_stylesheet(app: QApplication, settings: Settings, logger: logging.Logger) -> None:
    stylesheet_path = settings.custom_stylesheet_path or LIGHT_THEME_QSS
    if stylesheet_path.is_file():
        app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))
        logger.debug("Loaded stylesheet from %s", stylesheet_path)
    else:
        logger.warning(
            "Stylesheet not found at %s; using default Qt Fusion style.",
            stylesheet_path,
        )


def create_application(
    argv: list[str] | None = None,
    *,
    settings: Settings | None = None,
    modules: Sequence[BaseModule] | None = None,
    discover_plugins: bool = False,
) -> tuple[QApplication, ApplicationContext]:
    """Initialize settings, logging, plugins, database connectivity, and ``QApplication``."""
    cfg = settings or get_settings()
    cfg.ensure_runtime_directories()

    logger = configure_logging(cfg)
    logger.info(
        "Starting %s v%s (%s) — %s",
        cfg.app_name,
        cfg.app_version,
        cfg.environment,
        cfg.org_name,
    )

    database = DatabaseManager.from_settings(cfg)
    plugins = PluginManager()

    existing_app = QApplication.instance()
    if isinstance(existing_app, QApplication):
        qt_app = existing_app
    else:
        qt_app = QApplication(argv if argv is not None else sys.argv)

    qt_app.setApplicationName(cfg.app_name)
    qt_app.setOrganizationName(cfg.org_name)
    qt_app.setOrganizationDomain(ORG_DOMAIN)
    qt_app.setApplicationVersion(cfg.app_version)
    qt_app.setStyle("Fusion")
    _load_stylesheet(qt_app, cfg, logger)

    context = ApplicationContext(
        settings=cfg,
        logger=logger,
        database=database,
        plugins=plugins,
        workers=WorkerManager(),
    )

    for module in modules or ():
        plugins.register(module)

    if discover_plugins:
        plugins.discover_entry_points()
        plugins.discover_directory(cfg.plugins_dir)

    # Notify modules before database.initialize() so module ORM models are registered on Base.metadata.
    plugins.notify_registered(context)
    database.initialize()
    plugins.initialize_all(context)

    qt_app.aboutToQuit.connect(context.shutdown)
    return qt_app, context


def create_main_window(context: ApplicationContext) -> MainWindow:
    """Build the ``MainWindow`` and mount all registered module views and actions."""
    db_connected = context.database.test_connection()
    backend = make_url(context.database.database_url).drivername
    registered_modules = context.plugins.list_modules()

    status = RuntimeStatus(
        app_name=context.settings.app_name,
        org_name=context.settings.org_name,
        app_version=context.settings.app_version,
        environment=context.settings.environment,
        database_connected=db_connected,
        database_backend=backend,
        module_count=len(registered_modules),
    )
    window = MainWindow(status)

    for module in registered_modules:
        widget = module.create_widget(context, parent=window)
        if widget is not None:
            window.register_module_view(
                module.metadata.id,
                module.metadata.name,
                widget,
                subtitle=module.metadata.description,
            )
        module.register_menu_actions(window, context)

    return window


def run(
    argv: list[str] | None = None,
    *,
    settings: Settings | None = None,
    modules: Sequence[BaseModule] | None = None,
    discover_plugins: bool = False,
) -> int:
    """Launch a Nazodesk desktop application and return its Qt exit code."""
    qt_app, context = create_application(
        argv,
        settings=settings,
        modules=modules,
        discover_plugins=discover_plugins,
    )
    window = create_main_window(context)
    window.show()
    return int(qt_app.exec())
