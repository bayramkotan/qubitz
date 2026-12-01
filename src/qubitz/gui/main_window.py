"""Main window: header, module list, current module page."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel, QListWidget,
                               QListWidgetItem, QMainWindow, QPushButton, QVBoxLayout, QWidget)

from .. import __version__, i18n, settings
from ..i18n import t
from . import theme
from .qubit_page import QubitPage

MODULES = ["nav.m1", "nav.m2", "nav.m3", "nav.m4", "nav.m5", "nav.m6", "nav.m7"]


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"qubitz {__version__}")
        self.resize(1360, 860)
        self.setMinimumSize(1100, 720)
        self.page: QubitPage | None = None
        self._build()

    def _build(self) -> None:
        old = self.page
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(20, 16, 20, 20)
        root.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(0)
        h1 = QLabel("⚛ qubitz" if theme.EMOJI else "qubitz")
        h1.setObjectName("h1")
        sub = QLabel(t("app.subtitle"))
        sub.setObjectName("sub")
        titles.addWidget(h1)
        titles.addWidget(sub)
        header.addLayout(titles)
        header.addStretch(1)
        theme_lbl = QLabel(t("theme.label") + ": " + t("theme." + theme.KEY))
        theme_lbl.setObjectName("muted")
        header.addWidget(theme_lbl)
        for key, pal in theme.THEMES.items():
            b = QPushButton()
            b.setObjectName("swatch")
            b.setFixedSize(26, 26)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(t("theme." + key))
            b.setAccessibleName(t("theme." + key))
            bg, dot = pal["SWATCH"]
            ring = theme.TEXT if key == theme.KEY else theme.BORDER
            b.setStyleSheet(
                "QPushButton#swatch { background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, "
                f"fx:0.5, fy:0.5, stop:0 {dot}, stop:0.36 {dot}, stop:0.42 {bg}, stop:1 {bg}); "
                f"border: 2px solid {ring}; border-radius: 13px; padding: 0; }}")
            b.clicked.connect(lambda _=False, k=key: self._on_theme(k))
            header.addWidget(b)
        header.addSpacing(18)
        lang_lbl = QLabel(t("lang"))
        lang_lbl.setObjectName("muted")
        header.addWidget(lang_lbl)
        self.lang = QComboBox()
        self.lang.setMinimumWidth(150)
        for code, name in i18n.LANGUAGES.items():
            self.lang.addItem(name, code)
        self.lang.setCurrentIndex(max(0, self.lang.findData(i18n.language())))
        self.lang.currentIndexChanged.connect(self._on_lang)
        header.addWidget(self.lang)
        root.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(16)
        nav = QListWidget()
        nav.setFixedWidth(290)
        nav.setWordWrap(True)
        nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        title = QListWidgetItem(t("nav.title").upper())
        title.setFlags(Qt.NoItemFlags)
        nav.addItem(title)
        for i, key in enumerate(MODULES):
            item = QListWidgetItem(t(key) if i == 0 or not theme.EMOJI else f"{t(key)}  🔒")
            if i > 0:
                item.setFlags(Qt.NoItemFlags)
                item.setToolTip(t("nav.soon"))
            nav.addItem(item)
        nav.setCurrentRow(1)
        body.addWidget(nav)

        if old is not None:
            self.page = QubitPage(old.qubit, old.step, old.history)
            self.page.done = set(old.done)
            self.page._update_done(None, initial=True)
        else:
            self.page = QubitPage()
        body.addWidget(self.page, 1)
        root.addLayout(body, 1)

        self.setCentralWidget(central)

    def _on_theme(self, key: str) -> None:
        if key == theme.KEY:
            return
        settings.set("theme", theme.apply(key))
        QApplication.instance().setStyleSheet(theme.QSS)
        self._build()

    def _on_lang(self) -> None:
        i18n.set_language(self.lang.currentData())
        self._build()
