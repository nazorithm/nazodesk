"""Command-line entry point for launching the Nazodesk reference application."""

from __future__ import annotations

import argparse
import sys

from nazodesk._version import __version__
from nazodesk.core.application import run
from nazodesk.modules.example import ExampleNotesModule
from nazodesk.plugins.base import BaseModule


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the ``nazodesk`` launcher."""
    parser = argparse.ArgumentParser(
        prog="nazodesk",
        description="Launch the Nazodesk desktop application shell.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--no-example",
        action="store_true",
        help="Launch the bare framework shell without the built-in Example Notes module.",
    )
    parser.add_argument(
        "--no-plugins",
        action="store_true",
        help="Disable automatic entry-point and directory plugin discovery.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and launch Nazodesk."""
    raw_args = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    args, qt_args = parser.parse_known_args(raw_args)

    modules: list[BaseModule] = [] if args.no_example else [ExampleNotesModule()]
    return run(
        [sys.argv[0], *qt_args],
        modules=modules,
        discover_plugins=not args.no_plugins,
    )


if __name__ == "__main__":
    raise SystemExit(main())
