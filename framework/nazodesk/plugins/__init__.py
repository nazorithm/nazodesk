"""Extensible module and plugin system for Nazodesk."""

from nazodesk.plugins.base import BaseModule, BasePlugin, ModuleMetadata, PluginMetadata
from nazodesk.plugins.manager import PluginManager

__all__ = [
    "BaseModule",
    "BasePlugin",
    "ModuleMetadata",
    "PluginManager",
    "PluginMetadata",
]
