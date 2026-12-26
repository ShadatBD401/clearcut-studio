from __future__ import annotations
import sys
from clearcut.logging_setup import setup_logging
from clearcut.config import APP_NAME


def main() -> int:
    setup_logging()
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError as e:
        print(f"PySide6 not installed: {e}", file=sys.stderr)
        return 1
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    from clearcut.ui.main_window import MainWindow
    w = MainWindow()
    w.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
