from __future__ import annotations
import subprocess
from clearcut.config import ffmpeg_path


def strip_own_metadata(src: str, dst: str, progress_cb=None) -> None:
    """Strip container + stream metadata from a file YOU own (privacy)."""
    cmd = [
        ffmpeg_path(), "-y", "-hide_banner", "-nostdin",
        "-i", src, "-map_metadata", "-1", "-map_chapters", "-1",
        "-c", "copy", "-movflags", "+faststart", dst,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    if progress_cb:
        progress_cb(1.0)
