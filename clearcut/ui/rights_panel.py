from __future__ import annotations
from PySide6.QtWidgets import (
    QFileDialog, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from clearcut.rights.ledger import export_report, list_records


class RightsPanel(QWidget):
    def __init__(self, project: str = "untitled", parent=None) -> None:
        super().__init__(parent)
        self.project = project
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["When", "Asset", "License", "Source", "Action"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table, 1)
        export_btn = QPushButton("Export signed rights report…")
        export_btn.setObjectName("Primary")
        export_btn.clicked.connect(self._export)
        layout.addWidget(export_btn)
        self.refresh()

    def set_project(self, project: str) -> None:
        self.project = project
        self.refresh()

    def refresh(self) -> None:
        recs = list_records(self.project)
        self.table.setRowCount(len(recs))
        for r, rec in enumerate(recs):
            for c, key in enumerate(("created_at", "asset", "license",
                                     "license_source", "action")):
                self.table.setItem(r, c, QTableWidgetItem(str(rec.get(key) or "")))

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Save rights report", f"{self.project}-rights.json",
            "JSON (*.json)",
        )
        if not path:
            return
        export_report(self.project, path)
        QMessageBox.information(self, "Saved", f"Rights report written to:\n{path}")
