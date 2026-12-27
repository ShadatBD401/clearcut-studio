from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

import pytest

from clearcut.media.transcode import JobCancelledError, _run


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
        with pytest.raises(JobCancelledError, match="cancelled"):
            _run(
                [sys.executable, "-c", "import time; print('started', flush=True); time.sleep(30)"],
                None,
                None,
                cancelled.is_set,
            )
    finally:
        timer.cancel()

    assert time.monotonic() - started < 5


def test_process_runner_drains_large_stderr_without_deadlock() -> None:
    progress: list[float] = []
    output = _run(
        [
            sys.executable,
            "-c",
            "import sys; sys.stderr.write('diagnostic\\n' * 10000); "
            "print('out_time_us=250000', flush=True)",
        ],
        1.0,
        progress.append,
    )

    assert progress == [0.25]
    assert "out_time_us=250000" in output


def test_cancelled_process_removes_partial_output(tmp_path: Path) -> None:
    output_path = tmp_path / "partial.mp4"
    output_path.write_text("incomplete", encoding="utf-8")
    cancelled = threading.Event()
    timer = threading.Timer(0.2, cancelled.set)
    timer.start()
    try:
        with pytest.raises(JobCancelledError, match="cancelled"):
            _run(
                [sys.executable, "-c", "import time; time.sleep(30)"],
                None,
                None,
                cancelled.is_set,
                str(output_path),
            )
    finally:
        timer.cancel()

    assert not output_path.exists()
