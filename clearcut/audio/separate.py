from __future__ import annotations
import shutil
import subprocess
from pathlib import Path
from clearcut.config import ffmpeg_path, cache_dir

DEMUCS_MODEL = "htdemucs"


def _require_demucs() -> None:
    if shutil.which("demucs") is None:
        raise RuntimeError(
            "Demucs not installed. Install with `pip install -e .[stems]`."
        )


def separate_stems(src: str, out_dir: str | None = None,
                   progress_cb=None) -> dict[str, str]:
    """Run Demucs to split a file into vocals / no_vocals stems."""
    _require_demucs()
    out = Path(out_dir or cache_dir() / "stems")
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["demucs", "--two-stems", "vocals", "-n", DEMUCS_MODEL,
           "-o", str(out), src]
    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        if progress_cb and "%" in line:
            # Demucs progress lines look like: " 42%|████ ... |"
            try:
                pct = int(line.strip().split("%", 1)[0].split()[-1])
                progress_cb(pct / 100.0)
            except (ValueError, IndexError):
                pass
    if proc.wait() != 0:
        raise RuntimeError("Demucs failed.")
    base = out / DEMUCS_MODEL / Path(src).stem
    return {
        "vocals": str(base / "vocals.wav"),
        "accompaniment": str(base / "no_vocals.wav"),
    }


def strip_music_keep_speech(
    src_video: str, dst: str, progress_cb=None,
) -> None:
    """Separate stems, discard music (accompaniment), remux the vocal stem
    back onto the untouched video."""
    stems = separate_stems(src_video, progress_cb=progress_cb)
    tmp = dst + ".video-only.mp4"
    subprocess.run(
        [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-i", src_video,
         "-an", "-c:v", "copy", tmp],
        check=True, capture_output=True,
    )
    subprocess.run(
        [ffmpeg_path(), "-y", "-hide_banner", "-nostdin",
         "-i", tmp, "-i", stems["vocals"],
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
         "-shortest", "-movflags", "+faststart", dst],
        check=True, capture_output=True,
    )
    Path(tmp).unlink(missing_ok=True)
    if progress_cb:
        progress_cb(1.0)
