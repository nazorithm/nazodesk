"""Path and packaged resource resolution helpers."""

from __future__ import annotations

from pathlib import Path


def get_package_dir() -> Path:
    """Return the root directory of the installed ``nazodesk`` package."""
    return Path(__file__).resolve().parent.parent


def get_resource_path(*parts: str) -> Path:
    """Resolve a path inside the ``nazodesk`` package directory."""
    return get_package_dir().joinpath(*parts)


def ensure_directory(path: Path) -> Path:
    """Create ``path`` (and any missing parents) if needed, then return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path
