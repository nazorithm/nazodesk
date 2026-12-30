"""Development environment verification script for Nazodesk."""

from __future__ import annotations

import importlib
import importlib.metadata
import os
import platform
import shutil
import sqlite3
import struct
import sys
from collections.abc import Callable
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRAMEWORK_DIR = PROJECT_ROOT / "framework"
if str(FRAMEWORK_DIR) not in sys.path:
    sys.path.insert(0, str(FRAMEWORK_DIR))

CORE_MODULES: list[tuple[str, str]] = [
    ("PySide6", "PySide6"),
    ("PySide6.QtWidgets", "PySide6"),
    ("PySide6.QtCore", "PySide6"),
    ("sqlalchemy", "SQLAlchemy"),
    ("alembic", "alembic"),
    ("pydantic", "pydantic"),
    ("pydantic_settings", "pydantic-settings"),
    ("dotenv", "python-dotenv"),
    ("argon2", "argon2-cffi"),
    ("cryptography", "cryptography"),
    ("keyring", "keyring"),
]

OPTIONAL_EXTRAS: list[tuple[str, str]] = [
    ("fastapi", "api"),
    ("requests", "api"),
    ("httpx", "api"),
    ("numpy", "data"),
    ("pandas", "data"),
    ("PIL", "documents"),
    ("reportlab", "documents"),
    ("openpyxl", "documents"),
    ("docx", "documents"),
    ("pymupdf", "documents"),
    ("psutil", "monitoring"),
    ("PyInstaller", "packaging"),
    ("nuitka", "packaging"),
]

DEV_CLIS: list[tuple[str, str]] = [
    ("pytest", "pytest"),
    ("ruff", "ruff"),
    ("mypy", "mypy"),
    ("alembic", "alembic"),
]


def _check_python_architecture() -> str:
    bits = struct.calcsize("P") * 8
    if bits != 64:
        raise RuntimeError(f"Expected 64-bit Python, detected {bits}-bit.")
    return f"Python {platform.python_version()} ({bits}-bit, {platform.machine()})"


def _check_virtual_environment() -> str:
    in_venv = sys.prefix != sys.base_prefix
    if not in_venv:
        raise RuntimeError(f"Not running inside a virtual environment (sys.prefix={sys.prefix}).")
    return f"Active venv at {sys.prefix}"


def _check_core_imports() -> str:
    failures: list[str] = []
    for module_name, dist_name in CORE_MODULES:
        try:
            importlib.import_module(module_name)
        except Exception as exc:
            failures.append(f"{module_name} ({dist_name}): {exc}")

    if failures:
        raise RuntimeError("; ".join(failures))
    return f"All {len(CORE_MODULES)} core runtime module imports verified"


def _check_optional_extras() -> str:
    available: list[str] = []
    missing: list[str] = []
    for module_name, extra_name in OPTIONAL_EXTRAS:
        try:
            importlib.import_module(module_name)
            available.append(module_name)
        except Exception:
            missing.append(f"{module_name}[{extra_name}]")
    if missing:
        return f"{len(available)}/{len(OPTIONAL_EXTRAS)} optional extras installed (not installed: {', '.join(missing)})"
    return f"All {len(OPTIONAL_EXTRAS)} optional extras installed"


def _check_dev_clis() -> str:
    found: list[str] = []
    missing: list[str] = []
    scripts_dir = Path(sys.executable).parent
    for cli_name, dist_name in DEV_CLIS:
        exe_candidate = scripts_dir / f"{cli_name}.exe"
        if exe_candidate.exists() or shutil.which(cli_name) is not None:
            try:
                ver = importlib.metadata.version(dist_name)
                found.append(f"{cli_name} ({ver})")
            except importlib.metadata.PackageNotFoundError:
                found.append(cli_name)
        else:
            missing.append(cli_name)
    if missing:
        return (
            f"Found: {', '.join(found) or 'none'} | Missing optional dev CLIs: {', '.join(missing)}"
        )
    return f"Verified CLIs: {', '.join(found)}"


def _check_pyside6_qt() -> str:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QObject, QThreadPool, Signal
    from PySide6.QtWidgets import QApplication, QMainWindow

    class _SignalProbe(QObject):
        ping = Signal(str)

    app = QApplication.instance()
    if not isinstance(app, QApplication):
        app = QApplication([])

    received: list[str] = []
    probe = _SignalProbe()
    probe.ping.connect(received.append)
    probe.ping.emit("ok")

    window = QMainWindow()
    window.setWindowTitle("Nazodesk Probe")
    pool_threads = QThreadPool.globalInstance().maxThreadCount()
    window.close()

    if received != ["ok"]:
        raise RuntimeError("Qt signal/slot delivery failed.")
    return f"QApplication, QMainWindow, Signals/Slots, QThreadPool (maxThreads={pool_threads}) OK"


def _check_sqlite_and_sqlalchemy() -> str:
    from sqlalchemy import text

    from nazodesk.core.database import DatabaseManager

    sqlite_ver = sqlite3.sqlite_version
    db = DatabaseManager("sqlite:///:memory:")
    try:
        db.initialize()
        with db.session_scope() as session:
            fk_enabled = session.execute(text("PRAGMA foreign_keys;")).scalar_one()
            if fk_enabled != 1:
                raise RuntimeError(f"Expected PRAGMA foreign_keys=1, got {fk_enabled}.")
    finally:
        db.dispose()
    return f"SQLite {sqlite_ver} + SQLAlchemy engine/session + PRAGMA foreign_keys=ON OK"


def _check_alembic() -> str:
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    alembic_ini = FRAMEWORK_DIR / "alembic.ini"
    if not alembic_ini.is_file():
        raise RuntimeError(f"Missing {alembic_ini}")
    cfg = Config(str(alembic_ini))
    script_dir = ScriptDirectory.from_config(cfg)
    heads = script_dir.get_heads()
    return f"Alembic config loaded (script_location={script_dir.dir}, heads={len(heads)})"


def _check_security_capability() -> str:
    from nazodesk.core.security import (
        decrypt_value,
        encrypt_value,
        generate_encryption_key,
        hash_password,
        verify_password,
    )

    hashed = hash_password("S3cur3!Nazodesk")
    if not verify_password(hashed, "S3cur3!Nazodesk"):
        raise RuntimeError("Argon2 verification failed for valid password.")
    if verify_password(hashed, "wrong-password"):
        raise RuntimeError("Argon2 verification accepted invalid password.")

    key = generate_encryption_key()
    token = encrypt_value("workspace-secret", key)
    if decrypt_value(token, key) != "workspace-secret":
        raise RuntimeError("Fernet encryption round-trip failed.")
    return "Argon2id password hashing + Fernet authenticated encryption OK"


def _check_plugin_and_example_module() -> str:
    from nazodesk.modules.example import ExampleNotesModule
    from nazodesk.plugins import PluginManager

    manager = PluginManager()
    manager.register(ExampleNotesModule())
    modules = manager.list_modules()
    if len(modules) != 1 or modules[0].metadata.id != "nazodesk.example_notes":
        raise RuntimeError("Failed to register built-in ExampleNotesModule.")
    return f"PluginManager verified ({modules[0].metadata.id} v{modules[0].metadata.version})"


def main() -> int:
    """Run all environment verification checks and report results."""
    checks: list[tuple[str, Callable[[], str]]] = [
        ("Python & 64-bit Arch", _check_python_architecture),
        ("Virtual Environment", _check_virtual_environment),
        ("Core Runtime Imports", _check_core_imports),
        ("Optional Extras", _check_optional_extras),
        ("Developer CLIs", _check_dev_clis),
        ("PySide6 / Qt 6", _check_pyside6_qt),
        ("SQLite & SQLAlchemy", _check_sqlite_and_sqlalchemy),
        ("Alembic Migrations", _check_alembic),
        ("Security (Argon2 + Fernet)", _check_security_capability),
        ("Plugin & Module System", _check_plugin_and_example_module),
    ]

    print("=" * 78)
    print("Nazodesk (Nazorithm) — Environment Verification")
    print("=" * 78)

    failures = 0
    for name, fn in checks:
        try:
            detail = fn()
            print(f"[PASS] {name:<28} | {detail}")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {name:<28} | {exc}")

    print("=" * 78)
    if failures:
        print(f"RESULT: FAILED ({failures} check(s) failed)")
        return 1
    print(f"RESULT: ALL {len(checks)} CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
