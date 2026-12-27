from __future__ import annotations
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from clearcut.claims.model import Claim


class TimelineWidget(QWidget):
    """Horizontal timeline: green keep ranges, red audio claims, amber video claims."""

    playhead_moved = Signal(float)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(96)
        self.setMouseTracking(True)
        self._duration = 1.0
        self._claims: list[Claim] = []
        self._keep: list[tuple[float, float]] = []
        self._playhead = 0.0

    # ---- data ----
    def set_duration(self, d: float) -> None:
        self._duration = max(0.001, float(d))
        self.update()

    def set_claims(self, claims: list[Claim]) -> None:
        self._claims = list(claims)
        self.update()

    def set_keep(self, keep: list[tuple[float, float]]) -> None:
        self._keep = list(keep)
        self.update()

    def set_playhead(self, t: float) -> None:
        self._playhead = max(0.0, min(self._duration, float(t)))
        self.update()

    # ---- helpers ----
    def _x(self, t: float) -> float:
        return (t / self._duration) * self.width()

    def _time_at(self, x: float) -> float:
        return max(0.0, min(self._duration, (x / max(1, self.width())) * self._duration))

    # ---- events ----
    def mousePressEvent(self, ev) -> None:
        self._playhead = self._time_at(ev.position().x())
        self.playhead_moved.emit(self._playhead)
        self.update()

    def mouseMoveEvent(self, ev) -> None:
        if ev.buttons() & Qt.LeftButton:
            self._playhead = self._time_at(ev.position().x())
            self.playhead_moved.emit(self._playhead)
            self.update()

    # ---- paint ----
    def paintEvent(self, ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.fillRect(self.rect(), QColor("#0f141a"))

        # ruler ticks
        p.setPen(QPen(QColor("#2a3340"), 1))
        for i in range(0, 11):
            x = self.width() * i / 10
            p.drawLine(int(x), self.height() - 12, int(x), self.height() - 4)
        p.setPen(QColor("#6b7684"))
        p.drawText(6, self.height() - 2, "0")
        p.drawText(self.width() - 46, self.height() - 2,
                   f"{self._duration:.1f}s")

        # keep regions (green band)
        for s, e in self._keep:
            p.fillRect(
                QRectF(self._x(s), 24, max(2.0, self._x(e) - self._x(s)), 26),
                QBrush(QColor(46, 160, 67, 120)),
            )

        # claims
        for c in self._claims:
            color = (
                QColor(230, 150, 40, 200) if c.claim_type == "video"
                else QColor(218, 54, 51, 200)
            )
            p.fillRect(
                QRectF(self._x(c.start), 60, max(3.0, self._x(c.end) - self._x(c.start)), 22),
                QBrush(color),
            )

        # playhead
        x = self._x(self._playhead)
        p.setPen(QPen(QColor("#ffffff"), 2))
        p.drawLine(int(x), 8, int(x), self.height() - 8)
        p.end()
