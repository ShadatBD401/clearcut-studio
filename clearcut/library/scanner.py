from __future__ import annotations
from pathlib import Path
from clearcut.media.probe import probe

AUDIO_EXT = {".wav", ".mp3", ".flac", ".aac", ".m4a", ".ogg", ".opus"}


def scan_library(root: str) -> list[dict]:
    items: list[dict] = []
    for p in Path(root).rglob("*"):
        if p.suffix.lower() in AUDIO_EXT and p.is_file():
            try:
                info = probe(str(p))
                items.append({"path": str(p), "name": p.stem,
                              "duration": info.duration})
            except Exception:
                pass
    items.sort(key=lambda x: x["name"].lower())
    return items
