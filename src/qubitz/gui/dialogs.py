"""Settings, About, Keyboard shortcuts and Update dialogs, plus the background update check."""
from __future__ import annotations

import platform
import threading

from PySide6.QtCore import QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel,
                               QPlainTextEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout)

from .. import __version__, i18n, settings
from ..content import concepts
from ..core import update as up
from ..i18n import t
from . import theme

LINKS = [
    ("GitHub", "https://github.com/bayramkotan/qubitz"),
    ("PyPI", "https://pypi.org/project/qubitz/"),
    ("npm", "https://www.npmjs.com/package/qubitz-js"),
    ("crates.io", "https://crates.io/crates/qubitz"),
]
SIZES = ("0.9", "1.0", "1.15", "1.3")
SPEEDS = ("0.5", "1.0", "1.5", "2.0")
DEFAULTS = {"theme": theme.DEFAULT, "font_scale": 1.0, "level": "standard", "anim_speed": 1.0,
            "check_updates": True}


def _num_key(value, keys) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        v = 1.0
    return min(keys, key=lambda k: abs(float(k) - v))


class SettingsDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("set.title"))
        self.setMinimumWidth(460)
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 20, 22, 18)
        root.setSpacing(16)
        title = QLabel(t("set.title"))
        title.setObjectName("h2")
        root.addWidget(title)
        form = QFormLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(12)

        self.lang = QComboBox()
        for code, name in i18n.LANGUAGES.items():
            self.lang.addItem(name, code)
        self.theme = QComboBox()
        for key in theme.THEMES:
            self.theme.addItem(t("theme." + key), key)
        self.size = QComboBox()
        for k in SIZES:
            self.size.addItem(t("size." + k), k)
        self.level = QComboBox()
        for lv in concepts.LEVELS:
            self.level.addItem(t("level." + lv), lv)
        self.level.setToolTip(t("level.tip"))
        self.speed = QComboBox()
        for k in SPEEDS:
            self.speed.addItem(t("speed." + k), k)
        self.check = QCheckBox(t("set.update"))
        for label, w in ((t("set.lang"), self.lang), (t("set.theme"), self.theme),
                         (t("set.size"), self.size), (t("set.level"), self.level),
                         (t("set.speed"), self.speed)):
            form.addRow(label, w)
        form.addRow("", self.check)
        root.addLayout(form)
        self._load(dict(DEFAULTS, **{k: settings.get(k, v) for k, v in DEFAULTS.items()},
                        language=i18n.language()))

        row = QHBoxLayout()
        defaults = QPushButton(t("set.defaults"))
        defaults.clicked.connect(lambda: self._load(dict(DEFAULTS, language=i18n.language())))
        cancel = QPushButton(t("set.cancel"))
        cancel.clicked.connect(self.reject)
        save = QPushButton(t("set.save"))
        save.setObjectName("primary")
        save.setDefault(True)
        save.clicked.connect(self._save)
        row.addWidget(defaults)
        row.addStretch(1)
        row.addWidget(cancel)
        row.addWidget(save)
        root.addLayout(row)

    def _load(self, v: dict) -> None:
        self.lang.setCurrentIndex(max(0, self.lang.findData(v["language"])))
        self.theme.setCurrentIndex(max(0, self.theme.findData(v["theme"])))
        self.size.setCurrentIndex(max(0, self.size.findData(_num_key(v["font_scale"], SIZES))))
        self.level.setCurrentIndex(max(0, self.level.findData(v["level"])))
        self.speed.setCurrentIndex(max(0, self.speed.findData(_num_key(v["anim_speed"], SPEEDS))))
        self.check.setChecked(bool(v["check_updates"]))

    def _save(self) -> None:
        i18n.set_language(self.lang.currentData())
        settings.set("theme", self.theme.currentData())
        settings.set("font_scale", float(self.size.currentData()))
        settings.set("level", self.level.currentData())
        settings.set("anim_speed", float(self.speed.currentData()))
        settings.set("check_updates", self.check.isChecked())
        self.accept()


class AboutDialog(QDialog):
    def __init__(self, parent=None, on_update=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("ab.title"))
        self.setMinimumWidth(520)
        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(12)
        h = QLabel("qubitz")
        h.setObjectName("h1")
        root.addWidget(h)
        v = QLabel(f"{t('st.version', v=__version__)}")
        v.setObjectName("muted")
        root.addWidget(v)
        d = QLabel(t("ab.desc"))
        d.setWordWrap(True)
        root.addWidget(d)
        try:
            import numpy
            import PySide6
            from PySide6.QtCore import qVersion
            libs = (f"Python {platform.python_version()} · PySide6 {PySide6.__version__} "
                    f"(Qt {qVersion()}) · NumPy {numpy.__version__}")
        except Exception:  # noqa: BLE001
            libs = f"Python {platform.python_version()}"
        links = " · ".join(f'<a href="{u}">{n}</a>' for n, u in LINKS)
        info = QLabel(
            f"<b>{t('ab.author')}:</b> Bayram Kotan<br>"
            f"<b>{t('ab.license')}:</b> MIT<br>"
            f"<b>{t('ab.libs')}:</b> {libs}<br>"
            f"<b>{t('ab.links')}:</b> {links}<br><br>"
            f"<span>{t('ab.fonts')}</span>")
        info.setTextFormat(Qt.RichText)
        info.setOpenExternalLinks(True)
        info.setWordWrap(True)
        root.addWidget(info)
        row = QHBoxLayout()
        if on_update:
            b = QPushButton(t("act.update"))
            b.clicked.connect(lambda: (self.accept(), on_update()))
            row.addWidget(b)
        row.addStretch(1)
        ok = QPushButton(t("up.close"))
        ok.setObjectName("primary")
        ok.clicked.connect(self.accept)
        row.addWidget(ok)
        root.addLayout(row)


SHORTCUTS = [
    ("X · Y · Z · H · S · T", "keys.gates"), ("M", "keys.m"), ("Shift+M", "keys.sm"),
    ("Ctrl+R", "act.reset"), ("F1", "act.explain"), ("Ctrl+G", "act.glossary"),
    ("Alt+←", "act.prev"), ("Alt+→", "act.next"), ("Ctrl+0", "act.view0"), ("F11", "act.full"),
    ("Ctrl+S", "act.save"), ("Ctrl+O", "act.open"), ("Ctrl+Shift+S", "act.shot"),
    ("Ctrl+,", "act.settings"), ("Ctrl+/", "act.keys"), ("Ctrl+Q", "act.quit"),
]


class ShortcutsDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("keys.title"))
        self.resize(520, 560)
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        tbl = QTableWidget(len(SHORTCUTS), 2)
        tbl.setHorizontalHeaderLabels([t("keys.key"), t("keys.does")])
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        tbl.setSelectionMode(QTableWidget.NoSelection)
        for i, (key, what) in enumerate(SHORTCUTS):
            tbl.setItem(i, 0, QTableWidgetItem(key))
            tbl.setItem(i, 1, QTableWidgetItem(t(what).replace("…", "").replace("&", "")))
        tbl.horizontalHeader().setStretchLastSection(True)
        tbl.resizeColumnToContents(0)
        root.addWidget(tbl)
        ok = QPushButton(t("up.close"))
        ok.clicked.connect(self.accept)
        root.addWidget(ok, 0, Qt.AlignRight)


class UpdateChecker(QObject):
    """Asks PyPI in a background thread; reports on the GUI thread through signals."""

    result = Signal(str)   # latest version
    failed = Signal(str)

    def start(self) -> None:
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self) -> None:
        try:
            self.result.emit(up.latest_version())
        except Exception as exc:  # noqa: BLE001 - offline, proxy, timeout …
            self.failed.emit(str(exc))


class UpdateDialog(QDialog):
    """Shows the result of a check and can run the update in place."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("up.title"))
        self.setMinimumWidth(560)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(22, 20, 22, 18)
        self.root.setSpacing(12)
        self.msg = QLabel(t("up.checking"))
        self.msg.setWordWrap(True)
        self.root.addWidget(self.msg)
        self.cmd = QPlainTextEdit()
        self.cmd.setReadOnly(True)
        self.cmd.setMaximumHeight(110)
        self.cmd.hide()
        self.root.addWidget(self.cmd)
        row = QHBoxLayout()
        self.copy = QPushButton(t("up.copy"))
        self.copy.hide()
        self.copy.clicked.connect(lambda: QGuiApplication.clipboard().setText(self._cmd_text))
        self.run = QPushButton(t("up.run"))
        self.run.setObjectName("primary")
        self.run.hide()
        self.run.clicked.connect(self._run)
        close = QPushButton(t("up.close"))
        close.clicked.connect(self.accept)
        row.addWidget(self.copy)
        row.addStretch(1)
        row.addWidget(close)
        row.addWidget(self.run)
        self.root.addLayout(row)
        self._cmd_text = ""
        self.checker = UpdateChecker(self)
        self.checker.result.connect(self._got)
        self.checker.failed.connect(lambda e: (self.msg.setText(t("up.fail", e=e)), self.adjustSize()))
        self.checker.start()

    def _got(self, latest: str) -> None:
        self._show(latest)
        self.adjustSize()

    def _show(self, latest: str) -> None:
        if not up.is_newer(latest):
            self.msg.setText(t("up.latest", v=__version__))
            return
        info = up.install_info()
        if info.editable:
            self.msg.setText(t("up.new", new=latest, cur=__version__) + "<br><br>" + t("up.dev"))
            return
        cmd = up.update_command(info)
        self._cmd_text = up.shell_text(cmd)
        self.msg.setText(t("up.new", new=latest, cur=__version__) + "<br>" + t("up.cmd"))
        self.cmd.setPlainText(self._cmd_text)
        self.cmd.show()
        self.copy.show()
        self.run.setVisible(info.writable)

    def _run(self) -> None:
        self.run.setEnabled(False)
        self.msg.setText(t("up.checking"))
        QGuiApplication.processEvents()
        try:
            code, out = up.run_update()
        except Exception as exc:  # noqa: BLE001
            code, out = 1, str(exc)
        self.msg.setText(t("up.done") if code == 0 else t("up.err"))
        self.cmd.setPlainText(out)


def open_url(url: str) -> None:
    QDesktopServices.openUrl(QUrl(url))


__all__ = ["AboutDialog", "LINKS", "SettingsDialog", "ShortcutsDialog", "UpdateChecker",
           "UpdateDialog", "open_url"]
