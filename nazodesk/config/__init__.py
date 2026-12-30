"""Configuration package for Nazodesk."""

from nazodesk.config.constants import (
    APP_IDENTIFIER,
    APP_NAME,
    APP_VERSION,
    ORG_DOMAIN,
    ORG_NAME,
    PLUGIN_ENTRY_POINT_GROUP,
)
from nazodesk.config.settings import Settings, clear_settings_cache, get_settings

__all__ = [
    "APP_IDENTIFIER",
    "APP_NAME",
    "APP_VERSION",
    "ORG_DOMAIN",
    "ORG_NAME",
    "PLUGIN_ENTRY_POINT_GROUP",
    "Settings",
    "clear_settings_cache",
    "get_settings",
]
