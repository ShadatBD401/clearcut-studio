from __future__ import annotations
import subprocess

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from clearcut.config import ffmpeg_path


def extract_envelope(path: str, buckets: int = 400, duration: float | None = None) -> np.ndarray:
    """Return a normalised 0..1 envelope of `buckets` samples using ffmpeg."""
    cmd = [
        ffmpeg_path(), "-v", "quiet", "-nostdin", "-i", path,
        "-ac", "1", "-ar", "8000", "-f", "s16le", "-",
    ]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        return np.zeros(buckets, dtype=np.float32)
    samples = np.frombuffer(p.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    if samples.size == 0:
        return np.zeros(buckets, dtype=np.float32)
    chunk = max(1, samples.size // buckets)
    trimmed = samples[: chunk * buckets]
    if trimmed.size == 0:
        return np.zeros(buckets, dtype=np.float32)
    env = np.abs(trimmed).reshape(buckets, chunk).mean(axis=1)
    m = env.max()
    if m > 0:
        env = env / m
    return env


class WaveformWidget(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(120)
        self._envelope = np.zeros(1, dtype=np.float32)
        self._playhead = 0.0
        self._duration = 1.0

    def set_envelope(self, env: np.ndarray, duration: float) -> None:
        self._envelope = env if env.size else np.zeros(1, dtype=np.float32)
        self._duration = max(0.001, duration)
        self.update()

    def set_playhead(self, t: float) -> None:
        self._playhead = max(0.0, min(self._duration, t))
        self.update()

    def paintEvent(self, ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.fillRect(self.rect(), QColor("#0f141a"))
        if self._envelope.size < 2:
            p.end()
            return
        w, h = self.width(), self.height()
        mid = h // 2
        n = self._envelope.size
        bar_w = max(1.0, w / n)
        p.setPen(QPen(QColor("#2f81f7"), 1))
        for i, a in enumerate(self._envelope):
            x = int(i * bar_w)
            half = int(a * (h * 0.45))
            p.drawLine(x, mid - half, x, mid + half)
        # playhead
        px = int((self._playhead / self._duration) * w)
        p.setPen(QPen(QColor("#ffffff"), 2))
        p.drawLine(px, 0, px, h)
        p.end()
