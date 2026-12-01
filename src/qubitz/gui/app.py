"""Starts the Qt application."""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from .. import __version__
from . import theme
from .main_window import MainWindow


def run() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("qubitz")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")
    app.setStyleSheet(theme.QSS)
    win = MainWindow()
    win.show()
    return app.exec()
