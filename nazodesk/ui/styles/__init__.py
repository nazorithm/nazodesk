"""Bundled Qt Style Sheet (QSS) themes."""

from pathlib import Path

from nazodesk.config.constants import LIGHT_THEME_QSS, STYLES_DIR


def load_stylesheet_text(stylesheet_path: Path | None = None) -> str:
    """Read and return a QSS stylesheet file as UTF-8 text."""
    target = stylesheet_path or LIGHT_THEME_QSS
    return target.read_text(encoding="utf-8")


__all__ = ["LIGHT_THEME_QSS", "STYLES_DIR", "load_stylesheet_text"]
