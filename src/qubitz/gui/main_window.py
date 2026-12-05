"""Main window: menu bar, header, module list, current module page, status bar."""
from __future__ import annotations

import json
import math

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
                               QPushButton, QStackedWidget, QVBoxLayout, QWidget)

from .. import __version__, i18n, settings
from ..content import concepts
from ..core import GATES, Qubit
from ..i18n import t
from . import theme
from .dialogs import (DEFAULTS, LINKS, SIZES, AboutDialog, SettingsDialog, ShortcutsDialog,
                      UpdateChecker, UpdateDialog, open_url)
from .explain import GlossaryDialog
from .m2_gates import GatesPage
from .m3_measure import MeasurePage
from .m4_entangle import EntanglePage
from .m5_circuit import CircuitPage
from .m6_algorithms import AlgorithmsPage
from .m7_noise import NoisePage
from .qubit_page import QubitPage
from .tour import TourOverlay

MODULES = ["nav.m1", "nav.m2", "nav.m3", "nav.m4", "nav.m5", "nav.m6", "nav.m7"]
PAGE_CLASSES = [GatesPage, MeasurePage, EntanglePage, CircuitPage, AlgorithmsPage, NoisePage]


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"qubitz {__version__}")
        self.resize(1360, 880)
        self.setMinimumSize(1100, 740)
        self.page: QubitPage | None = None
        self.pages: list = []
        self.module = int(settings.get("module", 0) or 0)
        self.explain_mode = False
        self.new_version: str | None = None
        self.glossary: GlossaryDialog | None = None
        self._build()
        self._shortcuts()
        if settings.get("check_updates", True):
            QTimer.singleShot(1500, self._check_updates_quietly)
        if not settings.get("tour_done", False):
            QTimer.singleShot(700, self.start_tour)

    # ---- building -----------------------------------------------------
    def _build(self) -> None:
        old = self.page
        QApplication.instance().setLayoutDirection(Qt.RightToLeft if i18n.is_rtl() else Qt.LeftToRight)
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(20, 12, 20, 12)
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

        self.explain_btn = QPushButton(t("explain.btn"))
        self.explain_btn.setObjectName("explain")
        self.explain_btn.setCheckable(True)
        self.explain_btn.setChecked(self.explain_mode)
        self.explain_btn.setToolTip(t("explain.tip"))
        self.explain_btn.setCursor(Qt.PointingHandCursor)
        self.explain_btn.toggled.connect(self.set_explain_mode)
        header.addWidget(self.explain_btn)
        header.addSpacing(10)

        self.level_box = QComboBox()
        for lv in concepts.LEVELS:
            self.level_box.addItem(t("level." + lv), lv)
        self.level_box.setCurrentIndex(max(0, self.level_box.findData(settings.get("level", "standard"))))
        self.level_box.setToolTip(t("level.tip"))
        self.level_box.currentIndexChanged.connect(lambda: self.set_level(self.level_box.currentData()))
        header.addWidget(self.level_box)
        header.addSpacing(18)

        self.swatches = []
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
            b.clicked.connect(lambda _=False, k=key: self.set_theme(k))
            header.addWidget(b)
            self.swatches.append(b)
        header.addSpacing(18)
        lang_lbl = QLabel(t("lang"))
        lang_lbl.setObjectName("muted")
        header.addWidget(lang_lbl)
        self.lang = QComboBox()
        self.lang.setMinimumWidth(150)
        for code, name in i18n.LANGUAGES.items():
            self.lang.addItem(name, code)
        self.lang.setCurrentIndex(max(0, self.lang.findData(i18n.language())))
        self.lang.currentIndexChanged.connect(lambda: self.set_language(self.lang.currentData()))
        header.addWidget(self.lang)
        root.addLayout(header)

        self.banner = QLabel(t("explain.on"))
        self.banner.setObjectName("task")
        self.banner.setVisible(self.explain_mode)
        root.addWidget(self.banner)

        body = QHBoxLayout()
        body.setSpacing(16)
        nav = QListWidget()
        self.nav = nav
        nav.setFixedWidth(290)
        nav.setWordWrap(True)
        nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        title = QListWidgetItem(t("nav.title").upper())
        title.setFlags(Qt.NoItemFlags)
        nav.addItem(title)
        for key in MODULES:
            nav.addItem(QListWidgetItem(t(key)))
        body.addWidget(nav)

        if old is not None:
            self.page = QubitPage(old.qubit, old.step, old.history)
            self.page.done = set(old.done)
            self.page.last_gate = old.last_gate
            self.page._update_done(None, initial=True)
            self.page.sphere.yaw, self.page.sphere.pitch = old.sphere.yaw, old.sphere.pitch
        else:
            self.page = QubitPage()
        self.stack = QStackedWidget()
        self.stack.addWidget(self.page)
        self.pages = [self.page] + [cls() for cls in PAGE_CLASSES]
        for pg in self.pages[1:]:
            self.stack.addWidget(pg)
        for pg in self.pages:
            pg.set_explain_mode(self.explain_mode)
            pg.glossaryRequested.connect(self.open_glossary)
        body.addWidget(self.stack, 1)
        nav.currentRowChanged.connect(lambda r: self.set_module(r - 1))
        self.module = max(0, min(len(self.pages) - 1, self.module))
        nav.setCurrentRow(self.module + 1)
        self.stack.setCurrentIndex(self.module)
        root.addLayout(body, 1)
        self.setCentralWidget(central)
        self._build_menus()
        self._build_status()

    def _act(self, menu, text: str, slot, shortcut: str | None = None, checkable=False,
             checked=False) -> QAction:
        a = QAction(text, self)
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        if checkable:
            a.setCheckable(True)
            a.setChecked(checked)
        a.triggered.connect(slot)
        menu.addAction(a)
        return a

    def _radio(self, menu, items, current, slot) -> None:
        group = QActionGroup(self)
        group.setExclusive(True)
        for value, text in items:
            a = QAction(text, self)
            a.setCheckable(True)
            a.setChecked(value == current)
            a.triggered.connect(lambda _=False, v=value: slot(v))
            group.addAction(a)
            menu.addAction(a)

    def _build_menus(self) -> None:
        mb = self.menuBar()
        mb.clear()
        f = mb.addMenu(t("menu.file"))
        self._act(f, t("act.reset"), lambda: self.current().reset(), "Ctrl+R")
        f.addSeparator()
        self._act(f, t("act.save"), self.save_state, "Ctrl+S")
        self._act(f, t("act.open"), self.open_state, "Ctrl+O")
        self._act(f, t("act.shot"), self.save_screenshot, "Ctrl+Shift+S")
        f.addSeparator()
        self._act(f, t("act.quit"), self.close, "Ctrl+Q")

        v = mb.addMenu(t("menu.view"))
        self._radio(v.addMenu(t("act.theme")), [(k, t("theme." + k)) for k in theme.THEMES],
                    theme.KEY, self.set_theme)
        self._radio(v.addMenu(t("act.lang")), list(i18n.LANGUAGES.items()), i18n.language(),
                    self.set_language)
        cur_size = min(SIZES, key=lambda k: abs(float(k) - theme.SCALE))
        self._radio(v.addMenu(t("act.size")), [(k, t("size." + k)) for k in SIZES], cur_size,
                    lambda k: self.set_scale(float(k)))
        v.addSeparator()
        self._act(v, t("act.full"), self.toggle_full, "F11", checkable=True,
                  checked=self.isFullScreen())
        self._act(v, t("act.view0"), self.reset_view, "Ctrl+0")

        le = mb.addMenu(t("menu.learn"))
        self._radio(le.addMenu(t("act.modules")), [(i, t(k)) for i, k in enumerate(MODULES)],
                    self.module, self.set_module)
        self._act(le, t("act.glossary"), lambda: self.open_glossary(""), "Ctrl+G")
        self.explain_action = self._act(le, t("act.explain"), lambda c: self.set_explain_mode(c),
                                        "F1", checkable=True, checked=self.explain_mode)
        self._radio(le.addMenu(t("act.level")), [(lv, t("level." + lv)) for lv in concepts.LEVELS],
                    settings.get("level", "standard"), self.set_level)
        le.addSeparator()
        self._act(le, t("act.prev"), lambda: self.lesson_step(-1), "Alt+Left")
        self._act(le, t("act.next"), lambda: self.lesson_step(1), "Alt+Right")
        self._act(le, t("act.restart"), self.restart_lesson)
        self._act(le, t("act.tour"), self.start_tour)

        s = mb.addMenu(t("menu.settings"))
        self._act(s, t("act.settings"), self.open_settings, "Ctrl+,")
        self._act(s, t("act.resetset"), self.reset_settings)

        h = mb.addMenu(t("menu.help"))
        self._act(h, t("act.update"), self.open_update)
        self._act(h, t("act.keys"), lambda: ShortcutsDialog(self).exec(), "Ctrl+/")
        h.addSeparator()
        web = h.addMenu(t("act.web"))
        for name, url in LINKS:
            self._act(web, name, lambda _=False, u=url: open_url(u))
        h.addSeparator()
        self._act(h, t("act.about"), lambda: AboutDialog(self, on_update=self.open_update).exec())

    def _build_status(self) -> None:
        sb = self.statusBar()
        for w in getattr(self, "_status_widgets", []):
            sb.removeWidget(w)
        ver = QLabel(t("st.version", v=__version__))
        widgets = [ver]
        if self.new_version:
            b = QPushButton(t("up.badge", v=self.new_version))
            b.setObjectName("update")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(self.open_update)
            widgets.insert(0, b)
        for w in widgets:
            sb.addPermanentWidget(w)
        self._status_widgets = widgets

    def _shortcuts(self) -> None:
        for name in GATES:
            QShortcut(QKeySequence(name), self, lambda n=name: self._call("apply_gate", n))
        QShortcut(QKeySequence("M"), self, lambda: self._call("measure"))
        QShortcut(QKeySequence("Shift+M"), self, lambda: self._call("sample"))

    # ---- tour ---------------------------------------------------------
    def start_tour(self) -> None:
        if not self.isVisible():
            return
        self.set_module(0)
        pg = self.page
        steps = [
            (lambda: None, "tour.s1"), (lambda: self.nav, "tour.s2"), (lambda: pg.sphere, "tour.s3"),
            (lambda: pg.gate_buttons["H"], "tour.s4"), (lambda: pg.body, "tour.s5"),
            (lambda: pg.bars, "tour.s6"), (lambda: self.explain_btn, "tour.s7"),
            (lambda: self.level_box, "tour.s8"),
            (lambda: self.swatches[len(self.swatches) // 2] if self.swatches else None, "tour.s9"),
            (lambda: self.menuBar(), "tour.s10"),
        ]
        self._tour = TourOverlay(self, steps, on_finish=lambda: settings.set("tour_done", True))
        self._tour.start()

    # ---- modules ------------------------------------------------------
    def current(self):
        return self.pages[self.module] if self.pages else self.page

    def _call(self, method: str, *args) -> None:
        fn = getattr(self.current(), method, None)
        if callable(fn):
            fn(*args)

    def set_module(self, i: int) -> None:
        if not 0 <= i < len(self.pages):
            return
        self.module = i
        settings.set("module", i)
        self.stack.setCurrentIndex(i)
        if self.nav.currentRow() != i + 1:
            self.nav.blockSignals(True)
            self.nav.setCurrentRow(i + 1)
            self.nav.blockSignals(False)

    def lesson_step(self, d: int) -> None:
        pg = self.current()
        if pg is self.page:
            pg._show_step(pg.step + d)
        else:
            pg.lesson.show_step(pg.lesson.step + d)

    # ---- actions ------------------------------------------------------
    def _restyle(self) -> None:
        QApplication.instance().setStyleSheet(theme.QSS)
        self._build()

    def set_theme(self, key: str) -> None:
        if key == theme.KEY:
            return
        settings.set("theme", theme.apply(key))
        self._restyle()

    def set_scale(self, factor: float) -> None:
        settings.set("font_scale", factor)
        theme.apply(theme.KEY, factor)
        self._restyle()

    def set_language(self, code: str) -> None:
        if code == i18n.language():
            return
        i18n.set_language(code)
        self._build()

    def set_level(self, lv: str) -> None:
        if lv not in concepts.LEVELS:
            return
        settings.set("level", lv)
        if self.level_box.currentData() != lv:
            self.level_box.blockSignals(True)
            self.level_box.setCurrentIndex(self.level_box.findData(lv))
            self.level_box.blockSignals(False)
        for pg in self.pages:
            pg.refresh_level()
        self._build_menus()

    def set_explain_mode(self, on: bool) -> None:
        self.explain_mode = bool(on)
        for pg in self.pages:
            pg.set_explain_mode(self.explain_mode)
        self.banner.setVisible(self.explain_mode)
        for w in (self.explain_btn, getattr(self, "explain_action", None)):
            if w is not None and w.isChecked() != self.explain_mode:
                w.blockSignals(True)
                w.setChecked(self.explain_mode)
                w.blockSignals(False)

    def toggle_full(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def reset_view(self) -> None:
        sphere = getattr(self.current(), "sphere", None)
        if sphere is not None:
            sphere.mouseDoubleClickEvent(None)

    def restart_lesson(self) -> None:
        pg = self.current()
        if pg is self.page:
            pg.done = set()
            pg._show_step(0)
        else:
            pg.lesson.done = set()
            pg.lesson.show_step(0)

    def open_glossary(self, cid: str = "") -> None:
        if self.glossary is None:
            self.glossary = GlossaryDialog(self, start=cid or None)
            self.glossary.action.connect(self.page_action)
            self.glossary.levelChanged.connect(lambda lv: self.set_level(lv))
            self.glossary.finished.connect(lambda _r: setattr(self, "glossary", None))
        elif cid:
            self.glossary.select(cid)
        self.glossary.show()
        self.glossary.raise_()
        self.glossary.activateWindow()

    def page_action(self, a) -> None:
        self.current().do_action(a)

    def open_settings(self) -> None:
        before = (i18n.language(), settings.get("theme"), settings.get("font_scale", 1.0))
        if SettingsDialog(self).exec():
            theme.apply(settings.get("theme", theme.DEFAULT), settings.get("font_scale", 1.0))
            after = (i18n.language(), settings.get("theme"), settings.get("font_scale", 1.0))
            if after != before:
                self._restyle()
            else:
                self._build()

    def reset_settings(self) -> None:
        if QMessageBox.question(self, t("set.title"), t("set.resetq")) != QMessageBox.Yes:
            return
        for k, v in DEFAULTS.items():
            settings.set(k, v)
        theme.apply(DEFAULTS["theme"], DEFAULTS["font_scale"])
        self._restyle()

    def open_update(self) -> None:
        UpdateDialog(self).exec()

    def _check_updates_quietly(self) -> None:
        self._checker = UpdateChecker(self)
        self._checker.result.connect(self._on_latest)
        self._checker.start()

    def _on_latest(self, latest: str) -> None:
        from ..core.update import is_newer
        if is_newer(latest):
            self.new_version = latest
            self._build_status()

    def save_state(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, t("act.save"), "qubitz-state.json", t("file.json"))
        if not path:
            return
        th, ph = self.page.qubit.angles()
        data = {"qubitz": __version__, "theta_deg": math.degrees(th), "phi_deg": math.degrees(ph),
                "history": self.page.history, "lesson_step": self.page.step}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        self.statusBar().showMessage(t("file.saved", p=path), 5000)

    def open_state(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, t("act.open"), "", t("file.json"))
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
            q = Qubit.from_angles(math.radians(float(d["theta_deg"])), math.radians(float(d["phi_deg"])))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            QMessageBox.warning(self, t("act.open"), t("file.bad", e=exc))
            return
        self.page.qubit = q
        self.page.history = [str(x) for x in d.get("history", [])][-50:]
        self.page.sphere.clear_trail()
        self.page._refresh()
        step = d.get("lesson_step")
        if isinstance(step, int):
            self.page._show_step(step, apply_setup=False)

    def save_screenshot(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, t("act.shot"), "qubitz.png", t("file.png"))
        if path:
            self.grab().save(path)
            self.statusBar().showMessage(t("file.saved", p=path), 5000)
