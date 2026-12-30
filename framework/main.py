"""Convenience launcher for the Nazodesk reference desktop application."""

from __future__ import annotations

import sys

from nazodesk.cli import main as cli_main


def main() -> int:
    """Start the Nazodesk desktop application and return its exit code."""
    return cli_main(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
