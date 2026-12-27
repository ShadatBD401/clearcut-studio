from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget,
)

from clearcut.claims.import_csv import parse_csv
from clearcut.claims.model import Claim


class ClaimPanel(QWidget):
    claims_imported = Signal(list)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Paste claim CSV from YouTube Studio or Facebook "
                                "(columns: title,start,end,claimant,type)"))
        self.text = QPlainTextEdit()
        self.text.setPlaceholderText(
            "title,start,end,claimant,type\n"
            "Song A,00:12,00:47,Label X,audio\n"
            "Clip B,01:20,01:55,Studio Y,video"
        )
        self.text.setMinimumHeight(140)
        layout.addWidget(self.text)

        row = QHBoxLayout()
        import_btn = QPushButton("Import claims")
        import_btn.setObjectName("Primary")
        import_btn.clicked.connect(self._import)
        row.addWidget(import_btn)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self._clear)
        row.addWidget(clear_btn)
        row.addStretch(1)
        layout.addLayout(row)

        layout.addWidget(QLabel("Imported claims:"))
        self.list = QListWidget()
        layout.addWidget(self.list, 1)

    def _import(self) -> None:
        text = self.text.toPlainText()
        try:
            claims = parse_csv(text)
        except ValueError as e:
            QMessageBox.critical(self, "Invalid CSV", str(e))
            return
        if not claims:
            QMessageBox.information(self, "Empty", "No rows found.")
            return
        self.list.clear()
        for c in claims:
            self.list.addItem(QListWidgetItem(
                f"{c.title} — {c.start:.1f}s → {c.end:.1f}s "
                f"({c.claim_type}) {c.claimant}"
            ))
        self.claims_imported.emit(claims)

    def _clear(self) -> None:
        self.text.clear()
        self.list.clear()
        self.claims_imported.emit([])

    def current_claims(self) -> list[Claim]:
        return []
