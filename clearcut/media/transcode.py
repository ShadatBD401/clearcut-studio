from __future__ import annotations
import subprocess
from typing import Callable

from clearcut.config import ffmpeg_path
from clearcut.media.probe import MediaInfo

ProgressCb = Callable[[float], None] | None


def _run(cmd: list[str], total_seconds: float | None, progress_cb: ProgressCb) -> None:
    """Run ffmpeg, emitting progress in 0..1 based on out_time_us."""
    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        line = line.strip()
        if line.startswith("out_time_us=") and total_seconds and progress_cb:
            try:
                micros = int(line.split("=", 1)[1])
                progress_cb(min(max(micros / 1_000_000 / total_seconds, 0.0), 1.0))
            except ValueError:
                pass
    stderr = proc.stderr.read() if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed:\n{stderr[-2000:]}")


def _base_cmd() -> list[str]:
    # -nostdin prevents ffmpeg from consuming our stdin; -progress pipe:1
    # makes it print machine-readable progress on stdout.
    return [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-progress", "pipe:1"]


def remux(src: str, dst: str, progress_cb: ProgressCb = None) -> None:
    _run(
        _base_cmd() + ["-i", src, "-c", "copy", "-movflags", "+faststart", dst],
        None, progress_cb,
    )


def trim_keep_ranges(
    src: str, dst: str, keep: list[tuple[float, float]],
    info: MediaInfo, progress_cb: ProgressCb = None,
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
    _run(cmd, total, progress_cb)


def mute_ranges(
    src: str, dst: str, ranges: list[tuple[float, float]],
    info: MediaInfo, progress_cb: ProgressCb = None,
) -> None:
    """Mute audio during the listed ranges; video is stream-copied."""
    if not info.has_audio:
        remux(src, dst, progress_cb)
        return
    if not ranges:
        remux(src, dst, progress_cb)
        return
    expr = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in ranges)
    fc = f"[0:a]volume=enable='{expr}':volume=0[a]"
    cmd = _base_cmd() + [
        "-i", src, "-filter_complex", fc,
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", dst,
    ]
    _run(cmd, info.duration, progress_cb)
