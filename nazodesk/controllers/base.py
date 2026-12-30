"""Base controller class mediating between UI views and application services."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from nazodesk.core.logging_config import get_logger

if TYPE_CHECKING:
    from nazodesk.core.application import ApplicationContext


class BaseController:
    """Base class for presentation controllers coordinating views and services."""

    def __init__(
        self,
        context: ApplicationContext,
        *,
        logger: logging.Logger | None = None,
    ) -> None:
        self._context = context
        self._logger = logger or get_logger(
            f"{self.__class__.__module__}.{self.__class__.__name__}"
        )

    @property
    def context(self) -> ApplicationContext:
        """Return the shared ApplicationContext."""
        return self._context

    @property
    def logger(self) -> logging.Logger:
        """Return the controller logger."""
        return self._logger
