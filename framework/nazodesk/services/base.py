"""Base service class for domain and application logic."""

from __future__ import annotations

import logging

from nazodesk.core.database import DatabaseManager
from nazodesk.core.logging_config import get_logger


class BaseService:
    """Base class for UI-independent application services."""

    def __init__(
        self,
        database: DatabaseManager,
        *,
        logger: logging.Logger | None = None,
    ) -> None:
        self._database = database
        self._logger = logger or get_logger(
            f"{self.__class__.__module__}.{self.__class__.__name__}"
        )

    @property
    def database(self) -> DatabaseManager:
        """Return the DatabaseManager used for transactional persistence."""
        return self._database

    @property
    def logger(self) -> logging.Logger:
        """Return the service logger."""
        return self._logger
