# Changelog

All notable changes to **Nazodesk** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-29

### Added

- Reusable `nazodesk` Python package ready for standard wheel/sdist installation and PyPI distribution.
- Generic `MainWindow` shell with dynamic sidebar navigation, `QStackedWidget` workspace views, status bar, About dialog, and customizable QSS light theme (`light_theme.qss`).
- Extensible module and plugin system (`BaseModule`, `BasePlugin`, `ModuleMetadata`, `PluginManager`) supporting direct registration, Python entry-point discovery (`nazodesk.plugins`), and drop-in directory plugin discovery.
- Built-in reference module (`ExampleNotesModule`) demonstrating Nazodesk's layered pattern (ORM Model, Repository, Service, and PySide6 Widget).
- Reusable architectural base classes: `IDMixin`, `TimestampMixin`, `BaseRepository`, `BaseService`, `BaseController`, and Qt background worker primitives (`FunctionWorker`, `WorkerSignals`, `WorkerManager`).
- Core infrastructure: `ApplicationContext`, `DatabaseManager` (SQLAlchemy 2.x + SQLite WAL & foreign keys + Alembic batch migrations), typed `Settings` (`pydantic-settings`), rotating file/console logging, and security utilities (Argon2id, Fernet, OS keyring).
- CLI entry point (`nazodesk` / `python -m nazodesk`) and convenience launcher (`main.py`).
- Reorganized extractable runtime framework files into `framework/` cleanly separated from repository maintenance files (`.github/`, `docs/`, `scripts/`, `tests/`) to prepare for future GitHub-based CLI scaffolding.
- Added GitHub Actions CI workflow, issue/PR templates (`.github/`), and architecture documentation (`docs/architecture.md`).
- Automated unit, integration, and `pytest-qt` UI test suites.

### Changed

- Refactored the original accounting-specific prototype into a domain-agnostic desktop application framework.
- Moved optional dependencies (API/networking, data science, document generation, monitoring, packaging) into `pyproject.toml` extras so the core framework remains lightweight.

### Removed

- Removed hardcoded business-specific module placeholders (`accounting`, `customers`, `expenses`, `inventory`, `purchases`, `sales`, `reports`) and local development artifacts.
