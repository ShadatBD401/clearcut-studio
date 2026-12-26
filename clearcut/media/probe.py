from __future__ import annotations
import json
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from clearcut.config import ffprobe_path


@dataclass(frozen=True)
class MediaInfo:
    path: str
    duration: float
    width: int | None
    height: int | None
    fps: float | None
    has_video: bool
    has_audio: bool
    audio_channels: int | None
    audio_sample_rate: int | None
    container: str

    def fps_label(self) -> str:
        return f"@{self.fps:.2f} fps" if self.fps else ""


def _parse_fps(raw: str | None) -> float | None:
    if not raw or raw in ("0/0", "0"):
        return None
    try:
        f = Fraction(raw)
        return float(f) if f.denominator else None
    except (ValueError, ZeroDivisionError):
        return None


def probe(path: str) -> MediaInfo:
    cmd = [
        ffprobe_path(), "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", path,
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return MediaInfo(
        path=path,
        duration=float(fmt.get("duration", 0.0) or 0.0),
        width=int(v["width"]) if v and "width" in v else None,
        height=int(v["height"]) if v and "height" in v else None,
        fps=_parse_fps(v.get("avg_frame_rate")) if v else None,
        has_video=v is not None,
        has_audio=a is not None,
        audio_channels=int(a["channels"]) if a and "channels" in a else None,
        audio_sample_rate=int(a["sample_rate"]) if a and "sample_rate" in a else None,
        container=fmt.get("format_name", ""),
    )
