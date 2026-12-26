from __future__ import annotations
import os
import shutil
import sys
from pathlib import Path

APP_NAME = "ClearCut Studio"
APP_VERSION = "1.0.0"
ORG_NAME = "ClearCutStudio"


def app_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    d = base / ORG_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def cache_dir() -> Path:
    d = app_data_dir() / "cache"
    d.mkdir(exist_ok=True)
    return d


def logs_dir() -> Path:
    d = app_data_dir() / "logs"
    d.mkdir(exist_ok=True)
    return d


def _bundled_bin(name: str) -> Path | None:
    """Look for a bundled binary next to the package (PyInstaller-friendly)."""
    candidates = [
        Path(getattr(sys, "_MEIPASS", "")) / "ffmpeg" / name if hasattr(sys, "_MEIPASS") else None,
        Path(__file__).resolve().parent.parent / "resources" / "ffmpeg" / name,
    ]
    for c in candidates:
        if c and c.exists():
            return c
    return None


def ffmpeg_path() -> str:
    exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    p = _bundled_bin(exe)
    if p:
        return str(p)
    found = shutil.which("ffmpeg")
    if not found:
        raise RuntimeError(
            "FFmpeg not found. Run `python scripts/fetch_ffmpeg.py` or install "
            "FFmpeg and add it to your PATH."
        )
    return found


def ffprobe_path() -> str:
    exe = "ffprobe.exe" if sys.platform == "win32" else "ffprobe"
    p = _bundled_bin(exe)
    if p:
        return str(p)
    found = shutil.which("ffprobe")
    if not found:
        raise RuntimeError("ffprobe not found next to ffmpeg.")
    return found
