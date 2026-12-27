from __future__ import annotations
from PySide6.QtWidgets import (
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)
from clearcut.jobs.manager import JobManager


class JobPanel(QWidget):
    def __init__(self, manager: JobManager, parent=None) -> None:
        super().__init__(parent)
        self.manager = manager
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Job", "Status", "Progress"])
        self.table.horizontalHeader().setStretchLastSection(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table, 1)
        clear_btn = QPushButton("Clear finished jobs")
        clear_btn.clicked.connect(self._clear)
        layout.addWidget(clear_btn)

    def refresh(self) -> None:
        jobs = self.manager.all()
        self.table.setRowCount(len(jobs))
        for r, j in enumerate(reversed(jobs)):
            self.table.setItem(r, 0, QTableWidgetItem(j.id))
            self.table.setItem(r, 1, QTableWidgetItem(j.label))
            self.table.setItem(r, 2, QTableWidgetItem(j.status.value))
            self.table.setItem(r, 3, QTableWidgetItem(f"{int(j.progress * 100)}%"))

    def _clear(self) -> None:
        self.manager.clear_finished()
        self.refresh()
