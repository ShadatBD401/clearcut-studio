from __future__ import annotations

import subprocess
import sys
import threading
import time

import pytest

from clearcut.media.transcode import JobCancelled, _run


def test_process_runner_reports_ffmpeg_progress_protocol() -> None:
    progress: list[float] = []
    output = _run(
        [sys.executable, "-c", "print('out_time_us=500000')"],
        1.0,
        progress.append,
    )

    assert progress == [0.5]
    assert "out_time_us=500000" in output


def test_process_runner_terminates_child_when_cancelled() -> None:
    cancelled = threading.Event()
    timer = threading.Timer(0.2, cancelled.set)
    timer.start()
    started = time.monotonic()
    try:
        with pytest.raises(JobCancelled, match="cancelled"):
            _run(
                [sys.executable, "-c", "import time; print('started', flush=True); time.sleep(30)"],
                None,
                None,
                cancelled.is_set,
            )
    finally:
        timer.cancel()

    assert time.monotonic() - started < 5
