from __future__ import annotations
import json
import re
from typing import Callable

from clearcut.config import ffmpeg_path
from clearcut.media.transcode import _run

TARGET_LUFS = -14.0
TARGET_TRUE_PEAK = -1.0
TARGET_LRA = 11.0

_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.S)


def measure_loudness(path: str, cancel_cb: Callable[[], bool] | None = None) -> dict:
    cmd = [
        ffmpeg_path(), "-hide_banner", "-nostdin", "-i", path,
        "-af", f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TRUE_PEAK}:"
               f"LRA={TARGET_LRA}:print_format=json",
        "-f", "null", "-",
    ]
    output = _run(cmd, None, None, cancel_cb)
    m = _JSON_RE.search(output)
    if not m:
        raise RuntimeError("loudnorm did not produce statistics")
    return json.loads(m.group(0))


def normalize(src: str, dst: str, progress_cb=None,
              cancel_cb: Callable[[], bool] | None = None) -> dict:
    stats = measure_loudness(src, cancel_cb)
    af = (
        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TRUE_PEAK}:LRA={TARGET_LRA}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    cmd = [
        ffmpeg_path(), "-y", "-hide_banner", "-nostdin",
        "-progress", "pipe:1", "-i", src,
        "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", dst,
    ]
    _run(cmd, None, progress_cb, cancel_cb, dst)
    if progress_cb:
        progress_cb(1.0)
    return stats
