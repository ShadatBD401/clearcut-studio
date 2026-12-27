from __future__ import annotations
from typing import Callable

from clearcut.config import ffmpeg_path
from clearcut.media.transcode import _run


def strip_own_metadata(
    src: str,
    dst: str,
    progress_cb=None,
    cancel_cb: Callable[[], bool] | None = None,
) -> None:
    """Strip container + stream metadata from a file YOU own (privacy)."""
    cmd = [
        ffmpeg_path(), "-y", "-hide_banner", "-nostdin",
        "-i", src, "-map_metadata", "-1", "-map_chapters", "-1",
        "-c", "copy", "-movflags", "+faststart", dst,
    ]
    _run(cmd, None, progress_cb, cancel_cb, dst)
    if progress_cb:
        progress_cb(1.0)
