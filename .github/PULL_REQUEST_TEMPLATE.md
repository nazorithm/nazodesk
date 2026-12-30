## Summary

Describe the changes introduced in this pull request and why they are needed.

## Type of Change

- [ ] Bug fix
- [ ] New generic framework feature
- [ ] Architecture / refactoring
- [ ] Documentation update
- [ ] Tests / CI improvement

## Verification Checklist

- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy framework/nazodesk scripts tests framework/main.py` passes
- [ ] `pytest` passes (with `QT_QPA_PLATFORM=offscreen` where headless)
- [ ] Changes keep `framework/` free of development-only files and domain-specific logic
- [ ] Documentation (`README.md`, `docs/`, `CHANGELOG.md`) updated if applicable
