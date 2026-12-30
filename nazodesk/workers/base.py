"""Background worker primitives built on Qt's QThreadPool and Signals."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal


class WorkerSignals(QObject):
    """Qt signals emitted by background workers."""

    started = Signal()
    finished = Signal()
    result = Signal(object)
    error = Signal(Exception)
    progress = Signal(int)


class FunctionWorker(QRunnable):
    """Run an arbitrary Python callable on a Qt worker thread without blocking the UI."""

    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.setAutoDelete(False)
        self._fn = fn
        self._args = args
        self._kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        """Execute the wrapped callable and emit lifecycle signals."""
        self.signals.started.emit()
        try:
            output = self._fn(*self._args, **self._kwargs)
        except Exception as exc:
            self.signals.error.emit(exc)
        else:
            self.signals.result.emit(output)
        finally:
            self.signals.finished.emit()


class WorkerManager:
    """Thin facade over ``QThreadPool`` for submitting background tasks cleanly."""

    def __init__(self, thread_pool: QThreadPool | None = None) -> None:
        self._pool = thread_pool or QThreadPool.globalInstance()
        self._active_workers: set[FunctionWorker] = set()

    @property
    def max_thread_count(self) -> int:
        """Return the maximum number of threads managed by the pool."""
        return int(self._pool.maxThreadCount())

    def start(self, worker: FunctionWorker) -> FunctionWorker:
        """Start a prepared ``FunctionWorker`` while retaining its Python reference until done."""
        self._active_workers.add(worker)
        worker.signals.finished.connect(lambda w=worker: self._active_workers.discard(w))
        self._pool.start(worker)
        return worker

    def submit(
        self,
        fn: Callable[..., Any],
        *args: Any,
        on_result: Callable[[Any], None] | None = None,
        on_error: Callable[[Exception], None] | None = None,
        on_finished: Callable[[], None] | None = None,
        **kwargs: Any,
    ) -> FunctionWorker:
        """Schedule ``fn`` on the thread pool and optionally connect result/error callbacks."""
        worker = FunctionWorker(fn, *args, **kwargs)
        if on_result is not None:
            worker.signals.result.connect(on_result)
        if on_error is not None:
            worker.signals.error.connect(on_error)
        if on_finished is not None:
            worker.signals.finished.connect(on_finished)
        return self.start(worker)

    def wait_for_done(self, msecs: int = -1) -> bool:
        """Wait until all queued workers complete."""
        return bool(self._pool.waitForDone(msecs))
