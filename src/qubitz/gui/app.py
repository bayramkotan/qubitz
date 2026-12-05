"""Starts the Qt application."""
from __future__ import annotations

import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .. import __version__, settings
from . import theme
from .main_window import MainWindow


def run() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("qubitz")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")
    icon = theme.FONTS_DIR.parent / "icon.png"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    theme.load_fonts()
    theme.apply(settings.get("theme", theme.DEFAULT), settings.get("font_scale", 1.0))
    app.setStyleSheet(theme.QSS)
    win = MainWindow()
    win.show()
    return app.exec()
