# Nazodesk

**Nazodesk** is a generic, extensible Python desktop application framework developed by **Nazorithm**.

Built on **PySide6 (Qt 6)**, **SQLAlchemy 2.x**, **Alembic**, and **Pydantic Settings**, Nazodesk provides a clean, modular foundation for building any kind of cross-platform desktop application—including business management systems, accounting and financial tools, educational software, healthcare applications, inventory and POS systems, productivity utilities, and custom enterprise tools—without locking you into any single domain.

---

## Key Features

- **Domain-Agnostic Architecture**: Clean separation between core engine, configuration, persistence, repositories, services, controllers, UI components, background workers, and plugins.
- **Modular Plugin System**: Extend applications through `BaseModule` / `BasePlugin` subclasses registered directly in code, discovered automatically from installed packages via Python entry points (`nazodesk.plugins`), or loaded from a local `plugins/` directory.
- **Modern Qt 6 Desktop Shell**: Ready-to-use `MainWindow` with a dynamic navigation sidebar, `QStackedWidget` workspace views, menu/status bars, reusable widgets, and a customizable light QSS theme (`light_theme.qss`).
- **Database & Migrations Ready**: SQLAlchemy 2.x `DatabaseManager` with transactional `session_scope()`, automatic SQLite integrity PRAGMAs (`foreign_keys=ON`, WAL journaling, busy timeout), deterministic constraint naming, and Alembic SQLite batch-mode configuration.
- **Typed Configuration**: Environment-driven `Settings` powered by `pydantic-settings` with `.env` support and clean runtime directory management.
- **Built-In Security Utilities**: Argon2id password hashing (`argon2-cffi`), Fernet symmetric encryption (`cryptography`), and OS credential vault helpers (`keyring`).
- **Background Workers**: Non-blocking task execution on Qt's `QThreadPool` via `WorkerManager`, `FunctionWorker`, and `WorkerSignals`.
- **Centralized Logging & Exceptions**: Rotating file + console logging and a structured exception hierarchy (`ApplicationError`, `DatabaseError`, `SecurityError`, `ValidationError`, `ModuleError`, `PluginError`).
- **Lightweight Core with Optional Extras**: Install only the core framework or opt into `[api]`, `[data]`, `[documents]`, `[monitoring]`, or `[packaging]` extras as needed.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Desktop UI** | PySide6 (Qt 6), Qt Widgets, QSS stylesheets, `QThreadPool` / Signals & Slots |
| **Persistence & Migrations** | SQLAlchemy 2.x, SQLite (default, WAL + FK enabled), Alembic (batch mode) |
| **Configuration & Validation** | Pydantic v2, pydantic-settings, python-dotenv |
| **Security** | argon2-cffi (Argon2id), cryptography (Fernet), OS keyring |
| **Optional Extras** | `[api]` FastAPI/HTTPX/Requests · `[data]` NumPy/pandas · `[documents]` ReportLab/PyMuPDF/openpyxl/python-docx/Pillow · `[monitoring]` psutil · `[packaging]` PyInstaller/Nuitka |
| **Quality & Testing** | pytest, pytest-qt, coverage, Ruff, mypy |

> **Third-Party License Note**: Nazodesk itself is MIT-licensed. Runtime dependencies such as PySide6 (LGPL-3.0) and optional extras such as PyMuPDF (AGPL-3.0 / commercial) carry their own licenses—review them according to your distribution model.

---

## Project Architecture

See [docs/architecture.md](docs/architecture.md) for the full architecture and future CLI extraction design.

```text
nazodesk/                          # GitHub repository root
├── .github/                       # GitHub Actions CI, issue & PR templates
├── framework/                     # Extractable framework & starter layout (for future `nazodesk create .`)
│   ├── nazodesk/                  # Installable Python framework package
│   │   ├── _version.py            # Single source of truth for package version
│   │   ├── __init__.py            # Public framework API exports
│   │   ├── __main__.py            # `python -m nazodesk` entry point
│   │   ├── cli.py                 # `nazodesk` command-line launcher
│   │   ├── config/                # Constants and typed pydantic-settings configuration
│   │   ├── core/                  # App bootstrap, DB manager, logging, security, exceptions
│   │   ├── models/                # Declarative Base and reusable ORM mixins
│   │   ├── repositories/          # Generic BaseRepository[T] CRUD abstraction
│   │   ├── services/              # UI-independent BaseService layer
│   │   ├── controllers/           # Presentation BaseController layer
│   │   ├── workers/               # Qt background worker utilities
│   │   ├── plugins/               # BaseModule / BasePlugin contract & PluginManager
│   │   ├── modules/
│   │   │   └── example/           # Reference ExampleNotesModule (Model -> Repo -> Service -> Widget)
│   │   ├── ui/
│   │   │   ├── windows/           # Generic MainWindow shell & RuntimeStatus DTO
│   │   │   ├── widgets/           # Reusable Qt widgets (InfoCard)
│   │   │   ├── dialogs/           # Standard dialogs (About)
│   │   │   └── styles/            # Packaged QSS themes (light_theme.qss)
│   │   └── utils/                 # Package resource and directory helpers
│   ├── database/migrations/       # Portable Alembic migration environment (SQLite batch mode)
│   ├── resources/                 # Application asset directories (fonts, icons, images)
│   ├── plugins/                   # Drop-in user plugins directory
│   ├── backups/                   # Runtime backups directory
│   ├── logs/                      # Runtime logs directory
│   ├── alembic.ini                # Portable Alembic configuration
│   ├── main.py                    # Application launcher
│   ├── .env.example               # Environment configuration template
│   └── requirements.txt           # Core runtime dependencies
├── docs/                          # Development & architecture documentation
├── scripts/                       # Environment verification and UI benchmark utilities
├── tests/                         # Unit, integration, and pytest-qt UI test suites
├── pyproject.toml                 # Packaging, Ruff, mypy, pytest & coverage config
├── requirements.txt               # Delegates to framework/requirements.txt
└── requirements-dev.txt           # Development, testing & packaging dependencies
```

---

## System Requirements

- **Python**: 3.11, 3.12, 3.13, or 3.14 (64-bit recommended)
- **Operating Systems**: Windows, macOS, or Linux (desktop environment or `QT_QPA_PLATFORM=offscreen` for headless testing)

---

## Installation

### From PyPI (once published)

```bash
pip install nazodesk
```

With optional extras:

```bash
pip install "nazodesk[documents,data]"
pip install "nazodesk[all]"
```

### From Source (Development Setup)

```powershell
# 1. Create and activate a virtual environment (Windows PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install Nazodesk in editable mode with development tools
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# Optional: copy environment configuration template
Copy-Item framework\.env.example .env
```

### Launch the Reference Application

```powershell
# Via installed console script
nazodesk

# Or via Python module
python -m nazodesk

# Or from a source checkout
python framework/main.py
```

Pass `--no-example` to launch the empty framework shell without the reference Notes module, or `--no-plugins` to skip automatic plugin discovery.

---

## Creating a New Desktop Application with Nazodesk

Because Nazodesk is domain-agnostic, you configure your app's identity via `Settings` and supply your own modules:

```python
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from nazodesk import (
    ApplicationContext,
    BaseModule,
    ModuleMetadata,
    Settings,
    run,
)


class DashboardModule(BaseModule):
    @property
    def metadata(self) -> ModuleMetadata:
        return ModuleMetadata(
            id="myapp.dashboard",
            name="Dashboard",
            version="1.0.0",
            description="Primary workspace overview",
            order=10,
        )

    def create_widget(
        self,
        context: ApplicationContext,
        parent: QWidget | None = None,
    ) -> QWidget:
        widget = QWidget(parent)
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel(f"Welcome to {context.settings.app_name}!", widget))
        return widget


if __name__ == "__main__":
    settings = Settings(
        app_name="Clinic Manager",
        org_name="Acme Health",
        app_version="1.0.0",
        app_identifier="com.acme.clinicmanager",
    )
    raise SystemExit(run(settings=settings, modules=[DashboardModule()], discover_plugins=True))
```

---

## Configuring the Application

Nazodesk loads settings from environment variables (prefixed with `APP_`), an optional `.env` file, or explicit `Settings(...)` arguments:

| Environment Variable | Default | Description |
| --- | --- | --- |
| `APP_APP_NAME` | `Nazodesk` | Application display name |
| `APP_ORG_NAME` | `Nazorithm` | Organization / vendor name |
| `APP_APP_IDENTIFIER` | `com.nazorithm.nazodesk` | Reverse-DNS identifier (used for OS keyring service name) |
| `APP_ENVIRONMENT` | `development` | `development`, `testing`, or `production` |
| `APP_DEBUG` | `false` | Enables debug logging |
| `APP_DATABASE_PATH` | `database/nazodesk.db` | Local SQLite database file path (relative to `base_dir`) |
| `APP_DATABASE_URL` | *(empty)* | Explicit SQLAlchemy URL (overrides `APP_DATABASE_PATH`) |
| `APP_LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` |
| `APP_LOG_DIR` | `logs` | Directory for rotating log files |
| `APP_BACKUP_DIR` | `backups` | Directory for application backups |
| `APP_PLUGINS_DIR` | `plugins` | Directory scanned for drop-in Python plugins |
| `APP_CUSTOM_STYLESHEET_PATH` | *(empty)* | Optional path to a custom `.qss` stylesheet |

See [framework/.env.example](framework/.env.example) for a full template.

---

## Using the Database Layer

Define ORM models by inheriting from `Base` (and optionally `IDMixin`, `TimestampMixin`), wrap queries in a `BaseRepository`, and manage transactions with `DatabaseManager.session_scope()`:

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from nazodesk import Base, BaseRepository, BaseService, IDMixin, TimestampMixin


class Student(IDMixin, TimestampMixin, Base):
    __tablename__ = "students"

    full_name: Mapped[str] = mapped_column(String(150), nullable=False)


class StudentRepository(BaseRepository[Student]):
    def __init__(self, session):
        super().__init__(session, Student)


class StudentService(BaseService):
    def enroll(self, full_name: str) -> Student:
        with self.database.session_scope() as session:
            repo = StudentRepository(session)
            return repo.add(Student(full_name=full_name.strip()))
```

### Alembic Schema Migrations

Import your ORM models inside `framework/database/migrations/env.py` (or `database/migrations/env.py` in an extracted project), then run standard Alembic commands:

```powershell
# From the repository root:
alembic -c framework/alembic.ini revision --autogenerate -m "create initial tables"
alembic -c framework/alembic.ini upgrade head
alembic -c framework/alembic.ini current

# Inside framework/ or an extracted user project:
alembic revision --autogenerate -m "create initial tables"
alembic upgrade head
alembic current
```

---

## Creating Custom Modules

Every domain feature follows a clean, self-contained structure (see `framework/nazodesk/modules/example/` for the complete working reference):

```text
my_module/
├── models.py       # SQLAlchemy ORM models inheriting from nazodesk.Base
├── repository.py   # Subclasses of nazodesk.BaseRepository[T]
├── service.py      # UI-independent business logic subclassing nazodesk.BaseService
├── widget.py       # PySide6 QWidget views
└── module.py       # BaseModule subclass registering models, UI widgets, and menu actions
```

Key `BaseModule` lifecycle hooks:

1. `on_register(context)` — Runs **before** `database.initialize()`. Import your ORM models here so tables are registered on `Base.metadata`.
2. `on_initialize(context)` — Runs after the database is initialized. Perform startup setup or warm caches here.
3. `create_widget(context, parent)` — Return a `QWidget` to mount into `MainWindow`'s navigation sidebar, or `None` for headless background plugins.
4. `register_menu_actions(window, context)` — Optionally attach custom menu items to `MainWindow`.
5. `on_shutdown(context)` — Clean up resources gracefully when the application exits.

---

## Developing Plugins & Extensions

Nazodesk supports **two automatic plugin discovery mechanisms** when `discover_plugins=True`:

### 1. Drop-In Plugins (`plugins/` Directory)

Place a `.py` file or Python package inside your app's `plugins/` folder exposing either a `create_plugin()` factory function, a `PLUGIN` instance, or a concrete `BasePlugin` (`BaseModule`) subclass:

```python
# plugins/hello_plugin.py
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from nazodesk import ApplicationContext, BasePlugin, PluginMetadata


class HelloPlugin(BasePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            id="community.hello",
            name="Hello Plugin",
            version="1.0.0",
            description="Drop-in example plugin",
        )

    def create_widget(self, context: ApplicationContext, parent: QWidget | None = None) -> QWidget:
        widget = QWidget(parent)
        QVBoxLayout(widget).addWidget(QLabel("Loaded dynamically from plugins/", widget))
        return widget


def create_plugin() -> BasePlugin:
    return HelloPlugin()
```

### 2. Installable Third-Party Plugin Packages (Entry Points)

Publish a separate Python package that registers an entry point under `nazodesk.plugins` in its `pyproject.toml`:

```toml
[project.entry-points."nazodesk.plugins"]
my_extension = "my_nazodesk_plugin:create_plugin"
```

Once installed in the same Python environment, `PluginManager.discover_entry_points()` loads and registers it automatically.

---

## Running Tests & Quality Checks

```powershell
# Run the full test suite (headless Qt via offscreen platform)
pytest

# Run with coverage report
coverage run -m pytest
coverage report

# Lint and format checks
ruff check .
ruff format --check .

# Static type checking
mypy framework/nazodesk scripts tests framework/main.py

# Environment verification & UI startup benchmark
python scripts/check_environment.py
python scripts/benchmark_ui.py --offscreen --with-example
```

---

## Building a Distributable Desktop Application

Install the packaging extra (`pip install "nazodesk[packaging]"`), then bundle your application entry script with **PyInstaller** or **Nuitka**:

### PyInstaller Example

```powershell
pyinstaller --noconfirm --windowed --name MyDesktopApp `
    --collect-data nazodesk `
    framework/main.py
```

The `--collect-data nazodesk` flag ensures bundled Qt stylesheets (`light_theme.qss`) are included in the frozen application bundle.

### Nuitka Example

```powershell
python -m nuitka --standalone --enable-plugin=pyside6 `
    --include-package-data=nazodesk `
    --output-dir=dist `
    framework/main.py
```

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## License

Nazodesk is released under the [MIT License](LICENSE).
