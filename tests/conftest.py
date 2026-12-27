from __future__ import annotations
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None or (
        Path(__file__).resolve().parent.parent / "resources" / "ffmpeg"
    ).exists()


@pytest.fixture(scope="session")
def tiny_video(tmp_path_factory, ffmpeg_available):
    """Generate a 3s test clip with a tone, if FFmpeg is available."""
    if not ffmpeg_available:
        pytest.skip("ffmpeg not available")
    from clearcut.config import ffmpeg_path
    out = tmp_path_factory.mktemp("media") / "tiny.mp4"
    subprocess.run(
        [ffmpeg_path(), "-y", "-hide_banner", "-loglevel", "error",
         "-f", "lavfi", "-i", "testsrc=size=320x240:rate=24:duration=3",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
         "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
         str(out)],
        check=True,
    )
    return str(out)
