"""Lightweight UI startup and memory benchmark for Nazodesk."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

import psutil

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRAMEWORK_DIR = PROJECT_ROOT / "framework"
if str(FRAMEWORK_DIR) not in sys.path:
    sys.path.insert(0, str(FRAMEWORK_DIR))


def run_benchmark(*, offscreen: bool, iterations: int, with_example: bool) -> None:
    """Measure QApplication bootstrap, MainWindow creation, and memory footprint."""
    if offscreen:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"

    process = psutil.Process(os.getpid())
    rss_before_mb = process.memory_info().rss / (1024 * 1024)

    t0 = time.perf_counter()
    from nazodesk.config.settings import Settings
    from nazodesk.core.application import create_application, create_main_window
    from nazodesk.modules.example import ExampleNotesModule

    bench_dir = Path(tempfile.mkdtemp(prefix="nazodesk-bench-"))
    try:
        settings = Settings(
            base_dir=bench_dir,
            environment="testing",
            database_url="sqlite:///:memory:",
            log_level="WARNING",
        )
        modules = [ExampleNotesModule()] if with_example else []
        qt_app, context = create_application([], settings=settings, modules=modules)
        t_app_ms = (time.perf_counter() - t0) * 1000.0

        window_times_ms: list[float] = []
        for _ in range(iterations):
            start = time.perf_counter()
            window = create_main_window(context)
            window.show()
            qt_app.processEvents()
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            window_times_ms.append(elapsed_ms)
            window.close()
            window.deleteLater()
            qt_app.processEvents()

        rss_after_mb = process.memory_info().rss / (1024 * 1024)
        context.shutdown()
    finally:
        shutil.rmtree(bench_dir, ignore_errors=True)

    avg_window_ms = sum(window_times_ms) / len(window_times_ms)
    print("Nazodesk (Nazorithm) — UI Benchmark")
    print(f"  Platform Mode       : {'offscreen' if offscreen else 'desktop'}")
    print(f"  Example Module      : {'enabled' if with_example else 'disabled'}")
    print(f"  Bootstrap Time      : {t_app_ms:.2f} ms")
    print(f"  MainWindow Avg ({iterations}x) : {avg_window_ms:.2f} ms")
    print(f"  RSS Memory Before   : {rss_before_mb:.2f} MB")
    print(f"  RSS Memory After    : {rss_after_mb:.2f} MB")


def main() -> int:
    """Parse CLI arguments and run the UI benchmark."""
    parser = argparse.ArgumentParser(description="Benchmark PySide6 UI startup latency and memory.")
    parser.add_argument(
        "--offscreen",
        action="store_true",
        help="Run Qt using the offscreen platform plugin (headless mode).",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="Number of MainWindow instantiation iterations to average (default: 5).",
    )
    parser.add_argument(
        "--with-example",
        action="store_true",
        help="Include the built-in Example Notes module during benchmarking.",
    )
    args = parser.parse_args()
    run_benchmark(
        offscreen=args.offscreen,
        iterations=max(1, args.iterations),
        with_example=args.with_example,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
