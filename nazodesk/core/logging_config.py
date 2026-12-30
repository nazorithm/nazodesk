"""Centralized application logging configuration."""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from nazodesk.config.settings import Settings, get_settings

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_MANAGED_HANDLERS: set[logging.Handler] = set()


def configure_logging(settings: Settings | None = None) -> logging.Logger:
    """Configure rotating file and console logging for the application.

    Safe to call multiple times: existing handlers attached by this function
    are replaced to prevent duplicate log entries.
    """
    cfg = settings or get_settings()
    cfg.log_dir.mkdir(parents=True, exist_ok=True)

    log_file: Path = cfg.log_dir / cfg.log_filename
    level_name = "DEBUG" if cfg.debug else cfg.log_level
    level = getattr(logging, level_name, logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Remove previously attached handlers managed by this module
    for handler in list(_MANAGED_HANDLERS):
        if handler in root_logger.handlers:
            root_logger.removeHandler(handler)
        handler.close()
        _MANAGED_HANDLERS.discard(handler)

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=cfg.log_max_bytes,
        backupCount=cfg.log_backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    _MANAGED_HANDLERS.update({file_handler, console_handler})

    if not cfg.debug:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
        logging.getLogger("alembic").setLevel(logging.INFO)

    app_logger = logging.getLogger("nazodesk")
    app_logger.debug("Logging initialized at level %s (file: %s)", level_name, log_file)
    return app_logger


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced logger."""
    return logging.getLogger(name)
