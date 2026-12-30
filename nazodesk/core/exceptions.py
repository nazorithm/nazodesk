"""Centralized exception hierarchy for Nazodesk."""

from __future__ import annotations

from typing import Any


class ApplicationError(Exception):
    """Base exception for all framework, plugin, and domain errors."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "APPLICATION_ERROR",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}


class ConfigurationError(ApplicationError):
    """Raised when application configuration is invalid or missing."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="CONFIGURATION_ERROR", details=details)


class DatabaseError(ApplicationError):
    """Raised when a database operation fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="DATABASE_ERROR", details=details)


class DatabaseConnectionError(DatabaseError):
    """Raised when the database cannot be reached or verified."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, details=details)
        self.code = "DATABASE_CONNECTION_ERROR"


class MigrationError(DatabaseError):
    """Raised when database migration execution or inspection fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, details=details)
        self.code = "MIGRATION_ERROR"


class SecurityError(ApplicationError):
    """Raised when hashing, encryption, decryption, or keyring access fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="SECURITY_ERROR", details=details)


class ValidationError(ApplicationError):
    """Raised when input or domain validation fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="VALIDATION_ERROR", details=details)


class ModuleError(ApplicationError):
    """Raised when module registration, discovery, or lifecycle execution fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, code="MODULE_ERROR", details=details)


class PluginError(ModuleError):
    """Raised when loading or initializing an external plugin fails."""

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message, details=details)
        self.code = "PLUGIN_ERROR"
