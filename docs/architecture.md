# Nazodesk Architecture & Repository Layout

This document describes how the **Nazodesk** GitHub repository is structured, how runtime framework files are separated from repository-maintenance files, and how the repository prepares for future command-line scaffolding (e.g. `nazodesk create .`).

---

## 1. Repository-Level Separation

The repository separates **extractable framework files** from **repository development and maintenance files**:

```text
nazodesk/                      # GitHub repository root
├── framework/                 # Self-contained extractable framework & starter layout
│   ├── nazodesk/              # Installable Python framework package
│   ├── database/migrations/   # Portable Alembic migration environment
│   ├── resources/             # App-level asset folders (fonts, icons, images)
│   ├── plugins/               # Drop-in user plugin directory
│   ├── backups/               # Runtime backup directory placeholder
│   ├── logs/                  # Runtime log directory placeholder
│   ├── alembic.ini            # Portable Alembic config (uses %(here)s paths)
│   ├── main.py                # Application launcher entry point
│   ├── .env.example           # Environment configuration template
│   └── requirements.txt       # Core runtime dependencies
├── .github/                   # GitHub Actions CI, issue & PR templates (repo-only)
├── docs/                      # Architecture and developer documentation (repo-only)
├── scripts/                   # Benchmark and environment verification tools (repo-only)
├── tests/                     # Unit, integration, and pytest-qt UI tests (repo-only)
├── pyproject.toml             # Packaging, Ruff, mypy, pytest, coverage config
├── requirements.txt           # Delegates to framework/requirements.txt
├── requirements-dev.txt       # Development, QA, and packaging dependencies
├── README.md                  # Public GitHub overview and usage guide
├── CONTRIBUTING.md            # Contribution guidelines
├── CHANGELOG.md               # Release changelog
├── LICENSE                    # MIT License
└── .gitignore                 # Repository ignore rules
```

### Why `framework/` Is Isolated

When a future CLI installer (such as `nazodesk create .`) downloads the Nazodesk GitHub repository archive and initializes a user's directory, it only needs to extract the contents of `framework/` into the target directory.

As a result:

- User projects receive a **ready-to-run** desktop application layout (`nazodesk/`, `database/migrations/`, `resources/`, `plugins/`, `backups/`, `logs/`, `alembic.ini`, `main.py`, `.env.example`, `requirements.txt`).
- Repository-only maintenance files (`.github/`, `tests/`, `scripts/`, `docs/`, `CONTRIBUTING.md`, `CHANGELOG.md`, `requirements-dev.txt`, `pyproject.toml`) are **never copied** into end-user projects.
- There is **zero duplication** of source code: `pyproject.toml` points `setuptools` directly at `framework/` (`where = ["framework"]`, `include = ["nazodesk*"]`), so `pip install -e .` and `python -m build` consume the exact same source tree.

---

## 2. Internal Layered Architecture (`framework/nazodesk/`)

| Package | Responsibility |
| --- | --- |
| `nazodesk.core` | Application bootstrap (`ApplicationContext`, `create_application`, `run`), SQLAlchemy 2.x `DatabaseManager`, centralized rotating logging, Argon2/Fernet/keyring security utilities, and exception hierarchy. |
| `nazodesk.config` | Framework defaults (`constants.py`) and typed `pydantic-settings` configuration (`Settings`). Runtime paths resolve relative to `Settings.base_dir` (defaulting to `Path.cwd()`). |
| `nazodesk.models` | Declarative `Base` and domain-agnostic ORM mixins (`IDMixin`, `TimestampMixin`). |
| `nazodesk.repositories` | Generic typed `BaseRepository[ModelT]` for CRUD data access over SQLAlchemy sessions. |
| `nazodesk.services` | UI-independent `BaseService` coordinating repositories and transactions. |
| `nazodesk.controllers` | Presentation `BaseController` mediating between UI views and services. |
| `nazodesk.workers` | Non-blocking Qt `QThreadPool` helpers (`FunctionWorker`, `WorkerSignals`, `WorkerManager`). |
| `nazodesk.plugins` | Module/plugin contract (`BaseModule`, `BasePlugin`, `ModuleMetadata`) and `PluginManager` supporting explicit registration, Python entry-point discovery (`nazodesk.plugins`), and local directory discovery. |
| `nazodesk.modules.example` | Generic reference module (`ExampleNotesModule`) illustrating the full Model → Repository → Service → Widget flow without tying the framework to any business vertical. |
| `nazodesk.ui` | Generic PySide6 `MainWindow` shell with dynamic navigation, reusable widgets (`InfoCard`), dialogs, and packaged QSS theme (`light_theme.qss`). |
| `nazodesk.utils` | Package resource lookup and safe directory creation utilities. |

---

## 3. Portability Guarantees

- **Alembic**: `framework/alembic.ini` uses `%(here)s` for `script_location` and `prepend_sys_path`, so migrations work identically whether invoked from the GitHub repository (`alembic -c framework/alembic.ini heads`) or from an extracted project root (`alembic heads`).
- **Stylesheets & Package Data**: Bundled QSS themes resolve relative to `nazodesk`'s package directory (`PACKAGE_DIR`), working in source checkouts, extracted projects, and installed wheels alike.
- **Runtime Data**: Databases, logs, backups, resources, and drop-in plugins resolve relative to `Settings.base_dir` (current working directory by default), preventing writes into installed Python package directories.
