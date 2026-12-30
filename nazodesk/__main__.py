"""Support running Nazodesk via ``python -m nazodesk``."""

from __future__ import annotations

from nazodesk.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
