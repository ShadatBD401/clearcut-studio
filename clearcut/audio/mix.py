from __future__ import annotations
from typing import Callable

from clearcut.config import ffmpeg_path
from clearcut.media.transcode import _run


def replace_audio(
    video_src: str, audio_src: str, dst: str,
    *, loop_audio: bool = False, fade_out: float = 0.0,
    progress_cb=None, cancel_cb: Callable[[], bool] | None = None,
    duration: float | None = None,
) -> None:
    """Replace the audio track of `video_src` with `audio_src`.
    If `loop_audio` is True the audio is looped and cut at the video duration."""
    cmd = [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-progress", "pipe:1", "-i", video_src]
    if loop_audio:
        cmd += ["-stream_loop", "-1", "-i", audio_src]
    else:
        cmd += ["-i", audio_src]
    af = "aresample=async=1:first_pts=0"
    if fade_out > 0:
        af = f"afade=t=out:st=-{fade_out}:d={fade_out}," + af
    cmd += [
        "-map", "0:v", "-map", "1:a", "-shortest",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-af", af, "-movflags", "+faststart", dst,
    ]
    _run(cmd, duration, progress_cb, cancel_cb, dst)
