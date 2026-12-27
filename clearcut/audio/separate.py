from __future__ import annotations
import shutil
import subprocess
from queue import Empty, Queue
from threading import Thread
from typing import Callable
from pathlib import Path
from clearcut.config import ffmpeg_path, cache_dir
from clearcut.media.transcode import JobCancelledError, _run

DEMUCS_MODEL = "htdemucs"


def _require_demucs() -> None:
    if shutil.which("demucs") is None:
        raise RuntimeError(
            "Demucs not installed. Install with `pip install -e .[stems]`."
        )


def separate_stems(src: str, out_dir: str | None = None,
                   progress_cb=None, cancel_cb: Callable[[], bool] | None = None) -> dict[str, str]:
    """Run Demucs to split a file into vocals / no_vocals stems."""
    _require_demucs()
    out = Path(out_dir or cache_dir() / "stems")
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["demucs", "--two-stems", "vocals", "-n", DEMUCS_MODEL,
           "-o", str(out), src]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    assert proc.stdout is not None
    lines: Queue[str | None] = Queue()

    def drain_output() -> None:
        try:
            for output_line in proc.stdout:
                lines.put(output_line)
        finally:
            lines.put(None)

    reader = Thread(target=drain_output, name="demucs-output-reader", daemon=True)
    reader.start()
    output_closed = False
    tail: list[str] = []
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
            raise JobCancelledError("Stem separation cancelled by the user.")
        try:
            line = lines.get(timeout=0.1)
        except Empty:
            continue
        if line is None:
            output_closed = True
            continue
        tail.append(line)
        if len(tail) > 100:
            tail.pop(0)
        if progress_cb and "%" in line:
            # Demucs progress lines look like: " 42%|████ ... |"
            try:
                pct = int(line.strip().split("%", 1)[0].split()[-1])
                progress_cb(pct / 100.0)
            except (ValueError, IndexError):
                pass
    if proc.wait() != 0:
        raise RuntimeError(f"Demucs failed: {''.join(tail)[-2000:]}")
    base = out / DEMUCS_MODEL / Path(src).stem
    return {
        "vocals": str(base / "vocals.wav"),
        "accompaniment": str(base / "no_vocals.wav"),
    }


def strip_music_keep_speech(
    src_video: str, dst: str, progress_cb=None,
    cancel_cb: Callable[[], bool] | None = None,
) -> None:
    """Separate stems, discard music (accompaniment), remux the vocal stem
    back onto the untouched video."""
    stems = separate_stems(src_video, progress_cb=progress_cb, cancel_cb=cancel_cb)
    tmp = dst + ".video-only.mp4"
    _run(
        [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-progress", "pipe:1",
         "-i", src_video, "-an", "-c:v", "copy", tmp],
        None, progress_cb, cancel_cb, tmp,
    )
    _run(
        [ffmpeg_path(), "-y", "-hide_banner", "-nostdin", "-progress", "pipe:1",
         "-i", tmp, "-i", stems["vocals"],
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
         "-shortest", "-movflags", "+faststart", dst],
        None, progress_cb, cancel_cb, dst,
    )
    Path(tmp).unlink(missing_ok=True)
    if progress_cb:
        progress_cb(1.0)
