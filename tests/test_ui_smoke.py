from __future__ import annotations

import os

# Qt needs an offscreen platform in headless CI environments.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from clearcut.ui.main_window import MainWindow


def test_main_window_initializes_without_runtime_errors():
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    assert window.windowTitle()
    assert window.centralWidget() is not None
    window.close()
    app.processEvents()
