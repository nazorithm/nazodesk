"""Framework-wide default constants for Nazodesk."""

from __future__ import annotations

from pathlib import Path

from nazodesk._version import __version__
from nazodesk.utils.paths import get_package_dir

APP_NAME: str = "Nazodesk"
ORG_NAME: str = "Nazorithm"
ORG_DOMAIN: str = "nazorithm.com"
APP_VERSION: str = __version__
APP_IDENTIFIER: str = "com.nazorithm.nazodesk"

DEFAULT_DB_FILENAME: str = "nazodesk.db"
DEFAULT_LOG_FILENAME: str = "nazodesk.log"
DEFAULT_PLUGINS_DIRNAME: str = "plugins"
PLUGIN_ENTRY_POINT_GROUP: str = "nazodesk.plugins"

DEFAULT_WINDOW_WIDTH: int = 1200
DEFAULT_WINDOW_HEIGHT: int = 760
MIN_WINDOW_WIDTH: int = 960
MIN_WINDOW_HEIGHT: int = 640

PACKAGE_DIR: Path = get_package_dir()
STYLES_DIR: Path = PACKAGE_DIR / "ui" / "styles"
LIGHT_THEME_QSS: Path = STYLES_DIR / "light_theme.qss"
