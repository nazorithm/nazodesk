"""Unit tests verifying core imports, settings, logging, security, and base layers."""

from __future__ import annotations

import importlib
import struct
from pathlib import Path

import pytest

from nazodesk import (
    ApplicationError,
    ModuleError,
    PluginError,
    SecurityError,
    Settings,
    ValidationError,
    __version__,
)
from nazodesk.config.constants import APP_NAME, ORG_NAME
from nazodesk.core.logging_config import configure_logging
from nazodesk.core.security import (
    decrypt_value,
    encrypt_value,
    generate_encryption_key,
    hash_password,
    password_needs_rehash,
    verify_password,
)


@pytest.mark.unit
def test_python_64bit_and_version_exported() -> None:
    assert struct.calcsize("P") * 8 == 64
    assert isinstance(__version__, str) and len(__version__.split(".")) >= 3


@pytest.mark.unit
@pytest.mark.parametrize(
    "module_name",
    [
        "nazodesk",
        "nazodesk.config",
        "nazodesk.core",
        "nazodesk.models",
        "nazodesk.repositories",
        "nazodesk.services",
        "nazodesk.controllers",
        "nazodesk.workers",
        "nazodesk.plugins",
        "nazodesk.modules.example",
        "nazodesk.ui",
        "nazodesk.utils",
        "PySide6",
        "PySide6.QtWidgets",
        "sqlalchemy",
        "alembic",
        "pydantic",
        "pydantic_settings",
        "dotenv",
        "argon2",
        "cryptography",
        "keyring",
    ],
)
def test_core_package_imports(module_name: str) -> None:
    imported = importlib.import_module(module_name)
    assert imported is not None


@pytest.mark.unit
def test_settings_defaults_and_relative_paths(tmp_path: Path) -> None:
    cfg = Settings(base_dir=tmp_path)
    assert cfg.app_name == APP_NAME
    assert cfg.org_name == ORG_NAME
    assert cfg.database_path == (tmp_path / "database" / "nazodesk.db").resolve()
    assert cfg.log_dir == (tmp_path / "logs").resolve()
    assert cfg.backup_dir == (tmp_path / "backups").resolve()
    assert cfg.resources_dir == (tmp_path / "resources").resolve()
    assert cfg.plugins_dir == (tmp_path / "plugins").resolve()
    assert cfg.resolved_database_url.startswith("sqlite:///")


@pytest.mark.unit
def test_settings_custom_database_url_overrides_path(tmp_path: Path) -> None:
    cfg = Settings(base_dir=tmp_path, database_url="sqlite:///:memory:")
    assert cfg.resolved_database_url == "sqlite:///:memory:"


@pytest.mark.unit
def test_logging_configuration(test_settings: Settings) -> None:
    logger = configure_logging(test_settings)
    logger.info("Test log entry from Nazodesk unit suite.")
    log_files = list(test_settings.log_dir.glob("*.log"))
    assert len(log_files) == 1
    assert "Test log entry from Nazodesk unit suite." in log_files[0].read_text(encoding="utf-8")


@pytest.mark.unit
def test_exception_hierarchy() -> None:
    err = PluginError("broken plugin", details={"name": "demo"})
    assert isinstance(err, ModuleError)
    assert isinstance(err, ApplicationError)
    assert err.code == "PLUGIN_ERROR"
    assert err.details == {"name": "demo"}

    val_err = ValidationError("invalid input")
    assert val_err.code == "VALIDATION_ERROR"


@pytest.mark.unit
def test_argon2_password_hashing() -> None:
    secret = "Nazorithm#Nazodesk2026"
    hashed = hash_password(secret)

    assert hashed != secret
    assert hashed.startswith("$argon2id$")
    assert verify_password(hashed, secret) is True
    assert verify_password(hashed, "wrong-password") is False
    assert password_needs_rehash(hashed) is False

    with pytest.raises(SecurityError):
        hash_password("")


@pytest.mark.unit
def test_fernet_encryption_roundtrip() -> None:
    key = generate_encryption_key()
    wrong_key = generate_encryption_key()
    token = encrypt_value("sensitive-api-token", key)

    assert token != "sensitive-api-token"
    assert decrypt_value(token, key) == "sensitive-api-token"

    with pytest.raises(SecurityError):
        decrypt_value(token, wrong_key)
