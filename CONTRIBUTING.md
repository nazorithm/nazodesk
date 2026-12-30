# Contributing to Nazodesk

Thank you for your interest in contributing to **Nazodesk** by **Nazorithm**!

## Design Principles

- **Keep Nazodesk domain-agnostic.** Core framework code must never hardcode business-specific workflows (accounting, inventory, healthcare, etc.). Domain functionality belongs in modules or plugins.
- **Preserve clean layer boundaries.** Keep presentation (`ui/`), orchestration (`controllers/`), business logic (`services/`), persistence (`repositories/` and `models/`), and infrastructure (`core/`) cleanly separated.
- **Favor clarity over complexity.** Avoid unnecessary abstractions or third-party dependencies in the core package.

## Development Setup

```bash
git clone https://github.com/nazorithm/nazodesk.git
cd nazodesk

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If you are working on optional extras (such as document generation or packaging), install them as well:

```bash
python -m pip install -e ".[all,dev,packaging]"
```

## Coding Standards

- Target Python **3.11+** compatibility.
- Use full type annotations everywhere (`mypy` runs with `disallow_untyped_defs = true`).
- Format and lint with **Ruff** (`line-length = 100`).
- Write docstrings for public classes, functions, and modules.
- Never commit secrets, `.env` files, local `.db` files, logs, or temporary caches.

## Verification Checklist Before Opening a Pull Request

Run all checks locally and ensure they pass:

```bash
# 1. Lint & formatting check
ruff check .
ruff format --check .

# 2. Static type checking
mypy framework/nazodesk scripts tests framework/main.py

# 3. Automated test suite with coverage
coverage run -m pytest
coverage report

# 4. Environment sanity check
python scripts/check_environment.py
```

## Pull Request Guidelines

1. Create a focused branch from `main` (for example, `feat/plugin-hooks` or `fix/sqlite-pragma`).
2. Add or update unit, integration, or `pytest-qt` UI tests covering your changes.
3. Update `README.md` and `CHANGELOG.md` when adding or changing public APIs.
4. Keep pull requests concise with a clear summary of *what* changed and *why*.

## Reporting Issues

When opening an issue, please include:

- Operating system and Python version (`python --version`)
- Installed Nazodesk and PySide6 versions
- Minimal steps or code snippet to reproduce the issue
- Full traceback or relevant log output
