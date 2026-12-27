from __future__ import annotations
import inspect
import traceback
from typing import Any, Callable

from PySide6.QtCore import QThread, Signal

from clearcut.media.transcode import JobCancelled


class Job(QThread):
    """Runs a callable in a background thread; emits progress and completion."""
    progress = Signal(float)
    finished_ok = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def is_cancelled(self) -> bool:
        return self._cancelled

    def _progress(self, v: float) -> None:
        if not self._cancelled:
            self.progress.emit(max(0.0, min(1.0, float(v))))

    def run(self) -> None:  # noqa: D401
        try:
            kwargs = dict(self._kwargs)
            if _accepts_keyword(self._fn, "progress_cb"):
                kwargs["progress_cb"] = self._progress
            if _accepts_keyword(self._fn, "cancel_cb"):
                kwargs["cancel_cb"] = self.is_cancelled
            result = self._fn(*self._args, **kwargs)
            if self._cancelled:
                self.cancelled.emit()
            else:
                self.finished_ok.emit(result)
        except JobCancelled:
            self.cancelled.emit()
        except Exception as e:
            self.failed.emit(f"{type(e).__name__}: {e}\n\n{traceback.format_exc()}")


def _accepts_keyword(fn: Callable[..., Any], name: str) -> bool:
    try:
        signature = inspect.signature(fn)
        return name in signature.parameters or any(
            parameter.kind is inspect.Parameter.VAR_KEYWORD
            for parameter in signature.parameters.values()
        )
    except (TypeError, ValueError):
        return False
