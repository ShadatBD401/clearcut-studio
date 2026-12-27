from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup, QLabel, QPushButton, QVBoxLayout, QWidget
)


class Sidebar(QWidget):
    page_selected = Signal(str)
    theme_toggled = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(220)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        brand = QLabel("ClearCut Studio")
        brand.setObjectName("BrandLabel")
        layout.addWidget(brand)
        sub = QLabel("Copyright compliance suite")
        sub.setObjectName("BrandSub")
        layout.addWidget(sub)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        for key, label in [
            ("source", "1 · Source"),
            ("claims", "2 · Claims"),
            ("operations", "3 · Operations"),
            ("rights", "4 · Rights log"),
            ("jobs", "5 · Jobs"),
        ]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _=False, k=key: self.page_selected.emit(k))
            self._group.addButton(btn)
            layout.addWidget(btn)
            if key == "source":
                btn.setChecked(True)

        layout.addStretch(1)

        theme_btn = QPushButton("Toggle light / dark")
        theme_btn.clicked.connect(self.theme_toggled.emit)
        layout.addWidget(theme_btn)
