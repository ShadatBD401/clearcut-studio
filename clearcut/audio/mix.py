from __future__ import annotations
import subprocess
from clearcut.config import ffmpeg_path


def replace_audio(
    video_src: str, audio_src: str, dst: str,
    *, loop_audio: bool = False, fade_out: float = 0.0,
) -> None:
    """Replace the audio track of `video_src` with `audio_src`.
    If `loop_audio` is True the audio is looped and cut at the video duration."""
    cmd = [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-i", video_src]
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
    subprocess.run(cmd, check=True, capture_output=True)
