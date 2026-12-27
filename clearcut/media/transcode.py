from __future__ import annotations
import subprocess
from collections import deque
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from typing import Callable

from clearcut.config import ffmpeg_path
from clearcut.media.probe import MediaInfo

ProgressCb = Callable[[float], None] | None


class JobCancelledError(RuntimeError):
    """Raised when a user cancels a running media operation."""


def _run(
    cmd: list[str],
    total_seconds: float | None,
    progress_cb: ProgressCb,
    cancel_cb: Callable[[], bool] | None = None,
    output_path: str | None = None,
) -> str:
    """Run FFmpeg without pipe deadlocks and support cooperative cancellation."""
    input_paths = {
        Path(cmd[index + 1]).resolve()
        for index, value in enumerate(cmd[:-1])
        if value == "-i" and not cmd[index + 1].startswith("-")
    }

    def remove_partial_output() -> None:
        if output_path and Path(output_path).resolve() not in input_paths:
            Path(output_path).unlink(missing_ok=True)

    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    assert proc.stdout is not None
    lines: Queue[str | None] = Queue()

    def drain_output() -> None:
        try:
            for output_line in proc.stdout:
                lines.put(output_line)
        finally:
            lines.put(None)

    reader = Thread(target=drain_output, name="ffmpeg-output-reader", daemon=True)
    reader.start()
    tail: deque[str] = deque(maxlen=100)
    output_closed = False

    while not output_closed or proc.poll() is None:
        if cancel_cb and cancel_cb() and proc.poll() is None:
            try:
                proc.terminate()
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
                proc.wait()
            reader.join(timeout=1)
            remove_partial_output()
            raise JobCancelledError("Media operation cancelled by the user.")

        try:
            line = lines.get(timeout=0.1)
        except Empty:
            continue
        if line is None:
            output_closed = True
            continue

        tail.append(line)
        line = line.strip()
        if line.startswith("out_time_us=") and total_seconds and progress_cb:
            try:
                micros = int(line.split("=", 1)[1])
                progress_cb(min(max(micros / 1_000_000 / total_seconds, 0.0), 1.0))
            except ValueError:
                pass

    return_code = proc.wait()
    reader.join(timeout=1)
    output = "".join(tail)
    if return_code != 0:
        if cancel_cb and cancel_cb():
            if output_path:
                Path(output_path).unlink(missing_ok=True)
            raise JobCancelledError("Media operation cancelled by the user.")
        raise RuntimeError(f"FFmpeg failed (exit {return_code}):\n{output[-2000:]}")
    return output


def _base_cmd() -> list[str]:
    # -nostdin prevents ffmpeg from consuming our stdin; -progress pipe:1
    # makes it print machine-readable progress on stdout.
    return [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-progress", "pipe:1"]


def remux(src: str, dst: str, progress_cb: ProgressCb = None,
          cancel_cb: Callable[[], bool] | None = None) -> None:
    _run(
        _base_cmd() + ["-i", src, "-c", "copy", "-movflags", "+faststart", dst],
        None, progress_cb, cancel_cb, dst,
    )


def trim_keep_ranges(
    src: str, dst: str, keep: list[tuple[float, float]],
    info: MediaInfo, progress_cb: ProgressCb = None,
    cancel_cb: Callable[[], bool] | None = None,
) -> None:
    """
    Keep only the listed (start, end) ranges of *both* audio and video.
    Handles videos without audio gracefully.
    """
    if not keep:
        raise ValueError("No segments to keep.")
    filters: list[str] = []
    v_labels: list[str] = []
    a_labels: list[str] = []
    for i, (s, e) in enumerate(keep):
        filters.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}]")
        v_labels.append(f"[v{i}]")
        if info.has_audio:
            filters.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
            a_labels.append(f"[a{i}]")
    if info.has_audio:
        filters.append(
            "".join(v_labels) + f"concat=n={len(keep)}:v=1:a=0[v]"
        )
        filters.append(
            "".join(a_labels) + f"concat=n={len(keep)}:v=0:a=1[a]"
        )
        maps = ["-map", "[v]", "-map", "[a]"]
    else:
        filters.append("".join(v_labels) + f"concat=n={len(keep)}:v=1:a=0[v]")
        maps = ["-map", "[v]"]
    fc = ";".join(filters)
    total = sum(max(0.0, e - s) for s, e in keep)
    cmd = _base_cmd() + [
        "-i", src, "-filter_complex", fc, *maps,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-movflags", "+faststart",
    ]
    if info.has_audio:
        cmd += ["-c:a", "aac", "-b:a", "256k"]
    cmd += [dst]
    _run(cmd, total, progress_cb, cancel_cb, dst)


def mute_ranges(
    src: str, dst: str, ranges: list[tuple[float, float]],
    info: MediaInfo, progress_cb: ProgressCb = None,
    cancel_cb: Callable[[], bool] | None = None,
) -> None:
    """Mute audio during the listed ranges; video is stream-copied."""
    if not info.has_audio:
        remux(src, dst, progress_cb, cancel_cb)
        return
    if not ranges:
        remux(src, dst, progress_cb, cancel_cb)
        return
    expr = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in ranges)
    fc = f"[0:a]volume=enable='{expr}':volume=0[a]"
    cmd = _base_cmd() + [
        "-i", src, "-filter_complex", fc,
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", dst,
    ]
    _run(cmd, info.duration, progress_cb, cancel_cb, dst)
