from __future__ import annotations
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QWidget, QFileDialog,
)


class OperationsPanel(QWidget):
    """Buttons dispatch a named operation back to the main window."""

    operation_requested = Signal(str, dict)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Claim cleanup"))
        layout.addWidget(self._button("Trim out claimed segments", "trim"))
        layout.addWidget(self._button("Mute claimed segments", "mute"))

        layout.addSpacing(12)
        layout.addWidget(QLabel("Music / dialogue separation"))
        layout.addWidget(self._button(
            "Remove music, keep dialogue (Demucs)", "demucs"))

        layout.addSpacing(12)
        layout.addWidget(QLabel("Replace audio"))
        self.library_path = QLineEdit()
        self.library_path.setPlaceholderText("Local royalty-free audio file…")
        row = QHBoxLayout()
        row.addWidget(self.library_path, 1)
        pick = QPushButton("Browse…")
        pick.clicked.connect(self._pick_audio)
        row.addWidget(pick)
        layout.addLayout(row)
        self.loop_audio = QCheckBox("Loop audio to video length")
        layout.addWidget(self.loop_audio)
        layout.addWidget(self._button("Replace audio", "replace_audio"))

        layout.addSpacing(12)
        layout.addWidget(QLabel("Polish"))
        layout.addWidget(self._button("Normalize loudness to -14 LUFS", "loudness"))
        layout.addWidget(self._button("Strip MY OWN metadata (privacy)", "metadata"))
        layout.addWidget(self._button("Fast remux (stream copy)", "remux"))
        layout.addStretch(1)

    def _button(self, label: str, op: str) -> QPushButton:
        b = QPushButton(label)
        b.clicked.connect(lambda _=False, o=op: self.operation_requested.emit(o, {}))
        return b

    def _pick_audio(self) -> None:
        p, _ = QFileDialog.getOpenFileName(
            self, "Choose audio file", "", "Audio (*.wav *.mp3 *.flac *.aac *.m4a *.ogg)"
        )
        if p:
            self.library_path.setText(p)

    def audio_path(self) -> str:
        return self.library_path.text().strip()

    def loop(self) -> bool:
        return self.loop_audio.isChecked()
