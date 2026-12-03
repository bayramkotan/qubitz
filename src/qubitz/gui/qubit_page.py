"""Module 1 — the qubit and the Bloch sphere, with a guided lesson."""
from __future__ import annotations

import math
import re
import time

import numpy as np
from PySide6.QtCore import QEvent, QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                               QScrollArea, QSizePolicy, QSlider, QTextBrowser, QVBoxLayout,
                               QWidget)

from .. import settings
from ..content import concepts
from ..core import GATES, Qubit, rotate_vector, slerp
from ..core.lessons import MODULE1, setup_state
from ..i18n import language, t
from . import theme
from .explain import ConceptPopup, level
from .bloch_widget import BlochSphere
from .charts import Histogram, ProbBars

GATE_MS = 750
MEASURE_MS = 380


def _card() -> tuple[QFrame, QVBoxLayout]:
    f = QFrame()
    f.setObjectName("card")
    lay = QVBoxLayout(f)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(10)
    return f, lay


def _label(text: str = "", name: str | None = None, wrap: bool = True) -> QLabel:
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    lb.setWordWrap(wrap)
    lb.setTextFormat(Qt.RichText)
    return lb


def _speed() -> float:
    try:
        return max(0.25, min(4.0, float(settings.get("anim_speed", 1.0))))
    except (TypeError, ValueError):
        return 1.0


GATE_MATRIX = {
    "X": "[[0, 1], [1, 0]]", "Y": "[[0, −i], [i, 0]]", "Z": "[[1, 0], [0, −1]]",
    "H": "1/√2 · [[1, 1], [1, −1]]", "S": "[[1, 0], [0, i]]", "T": "[[1, 0], [0, e^{iπ/4}]]",
}


def linkify(html: str) -> str:
    """Turn bold terms of a lesson into links to their concept cards."""
    def sub(m):
        word = re.sub(r"<[^>]+>", "", m.group(1))
        cid = word.strip() if word.strip() in GATES else concepts.find_by_term(word)
        return f'<a href="concept:{cid}"><b>{m.group(1)}</b></a>' if cid else m.group(0)
    return re.sub(r"<b>(.*?)</b>", sub, html)


class QubitPage(QWidget):
    glossaryRequested = Signal(str)

    def __init__(self, qubit: Qubit | None = None, step: int = 0, history=None,
                 parent=None) -> None:
        super().__init__(parent)
        self.qubit = qubit or Qubit.zero()
        self.history: list[str] = list(history or [])
        self.step = step
        self.done: set[int] = set()
        self.rng = np.random.default_rng()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        self._anim = None
        self.explain_mode = False
        self.popup: ConceptPopup | None = None
        self.last_gate: str | None = None
        self._build()
        self._show_step(self.step, apply_setup=qubit is None)
        self._refresh()

    # ---- layout -------------------------------------------------------
    def _build(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        # left: sphere + controls
        left_card, left = _card()
        self.sphere = BlochSphere()
        left.addWidget(self.sphere, 1)
        self.sphere.conceptClicked.connect(self.show_concept)
        hint = _label(t("hint.sphere"), "muted")
        hint.setAlignment(Qt.AlignCenter)
        left.addWidget(hint)

        gates_h = _label(t("ctl.gates"), "h2")
        self._explainable(gates_h, "gate")
        left.addWidget(gates_h)
        gates_row = QHBoxLayout()
        self.gate_buttons: dict[str, QPushButton] = {}
        for name in GATES:
            b = QPushButton(name)
            b.setObjectName("gate")
            b.setToolTip(t("gate." + name))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, n=name: self.apply_gate(n))
            self._explainable(b, name, action=True)
            gates_row.addWidget(b)
            self.gate_buttons[name] = b
        gates_row.addStretch(1)
        self.reset_btn = QPushButton(theme.label(t("ctl.reset")))
        self.reset_btn.setCursor(Qt.PointingHandCursor)
        self.reset_btn.clicked.connect(self.reset)
        self._explainable(self.reset_btn, "ket0", action=True)
        gates_row.addWidget(self.reset_btn)
        left.addLayout(gates_row)

        hist_row = QHBoxLayout()
        hist_title = _label(t("ctl.history"), "muted", wrap=False)
        self._explainable(hist_title, "history")
        hist_row.addWidget(hist_title)
        self.history_lbl = _label("", None)
        self._explainable(self.history_lbl, "history")
        hist_row.addWidget(self.history_lbl, 1)
        left.addLayout(hist_row)

        angles_h = _label(t("ctl.angles"), "h2")
        self._explainable(angles_h, "bloch")
        left.addWidget(angles_h)
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        self.theta = QSlider(Qt.Horizontal)
        self.theta.setRange(0, 180)
        self.phi = QSlider(Qt.Horizontal)
        self.phi.setRange(0, 359)
        self.theta_val = _label("", wrap=False)
        self.phi_val = _label("", wrap=False)
        for v in (self.theta_val, self.phi_val):
            v.setMinimumWidth(48)
        theta_l, phi_l = _label(t("ctl.theta"), wrap=False), _label(t("ctl.phi"), wrap=False)
        for w, cid, act in ((theta_l, "theta", False), (self.theta, "theta", True),
                            (self.theta_val, "theta", False), (phi_l, "phi", False),
                            (self.phi, "phi", True), (self.phi_val, "phi", False)):
            self._explainable(w, cid, action=act)
        grid.addWidget(theta_l, 0, 0)
        grid.addWidget(self.theta, 0, 1)
        grid.addWidget(self.theta_val, 0, 2)
        grid.addWidget(phi_l, 1, 0)
        grid.addWidget(self.phi, 1, 1)
        grid.addWidget(self.phi_val, 1, 2)
        grid.setColumnStretch(1, 1)
        left.addLayout(grid)
        self.theta.valueChanged.connect(self._on_slider)
        self.phi.valueChanged.connect(self._on_slider)
        root.addWidget(left_card, 4)

        # right: lesson + state
        right = QVBoxLayout()
        right.setSpacing(16)

        les_card, les = _card()
        self.step_lbl = _label("", "muted", wrap=False)
        self.step_title = _label("", "h2")
        top = QHBoxLayout()
        top.addWidget(self.step_title, 1)
        top.addWidget(self.step_lbl)
        les.addLayout(top)
        self.body = QTextBrowser()
        self.body.setOpenLinks(False)
        self.body.anchorClicked.connect(self._on_anchor)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Ignored)
        self.body.setMinimumHeight(150)
        self.body.document().setDefaultStyleSheet(
            f"p {{ margin: 0 0 8px 0; line-height: 140%; }} b {{ color: {theme.TEXT}; }}"
            f"li {{ margin-bottom: 4px; }} a {{ color: {theme.LINK}; text-decoration: underline; }}")
        les.addWidget(self.body, 1)
        self.expert_lbl = _label("", "expert")
        les.addWidget(self.expert_lbl)
        self.task_lbl = _label("", "task")
        les.addWidget(self.task_lbl)
        self.done_lbl = _label(theme.label(t("les.done")), "done")
        les.addWidget(self.done_lbl)
        nav = QHBoxLayout()
        self.prev_btn = QPushButton(t("les.prev"))
        self.next_btn = QPushButton(t("les.next"))
        for b in (self.prev_btn, self.next_btn):
            b.setCursor(Qt.PointingHandCursor)
        self.prev_btn.clicked.connect(lambda: self._show_step(self.step - 1))
        self.next_btn.clicked.connect(lambda: self._show_step(self.step + 1))
        nav.addWidget(self.prev_btn)
        nav.addStretch(1)
        nav.addWidget(self.next_btn)
        les.addLayout(nav)
        right.addWidget(les_card, 1)

        st_card, st = _card()
        st_title = _label(t("st.title"), "h2")
        self._explainable(st_title, "qubit")
        st.addWidget(st_title)
        self.ket_lbl = _label("", "ket")
        self._explainable(self.ket_lbl, "ket")
        st.addWidget(self.ket_lbl)
        self.plain_lbl = _label("", None)
        self._explainable(self.plain_lbl, "probability")
        st.addWidget(self.plain_lbl)
        self.angles_lbl = _label("", "muted")
        self._explainable(self.angles_lbl, "bloch")
        st.addWidget(self.angles_lbl)
        self.expert_state = _label("", "expert")
        self._explainable(self.expert_state, "amplitude")
        st.addWidget(self.expert_state)
        prob_l = _label(t("st.prob"), None)
        self._explainable(prob_l, "probability")
        st.addWidget(prob_l)
        self.bars = ProbBars()
        self._explainable(self.bars, "probability")
        st.addWidget(self.bars)
        self.hist = Histogram()
        self.hist.empty_text = t("st.sample.empty")
        self._explainable(self.hist, "histogram")
        btns = QHBoxLayout()
        self.measure_btn = QPushButton(theme.label(t("st.measure")))
        self.measure_btn.setObjectName("primary")
        self.sample_btn = QPushButton(theme.label(t("st.sample")))
        for b in (self.measure_btn, self.sample_btn):
            b.setCursor(Qt.PointingHandCursor)
        self.measure_btn.clicked.connect(self.measure)
        self.sample_btn.clicked.connect(self.sample)
        self._explainable(self.measure_btn, "measurement", action=True)
        self._explainable(self.sample_btn, "shots", action=True)
        btns.addWidget(self.measure_btn)
        btns.addWidget(self.sample_btn)
        st.addLayout(btns)
        out = QHBoxLayout()
        self.result_lbl = _label("", "result")
        self.result_lbl.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self._explainable(self.result_lbl, "collapse")
        out.addWidget(self.result_lbl, 1)
        out.addWidget(self.hist, 1)
        st.addLayout(out, 1)
        right.addWidget(st_card, 1)

        # the right column scrolls instead of squeezing its cards when the window is short
        holder = QWidget()
        holder.setObjectName("rightcol")
        holder.setLayout(right)
        right.setContentsMargins(0, 0, 4, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(holder)
        root.addWidget(scroll, 3)

    # ---- lesson -------------------------------------------------------
    def _show_step(self, i: int, apply_setup: bool = True) -> None:
        i = max(0, min(len(MODULE1) - 1, i))
        self.step = i
        s = MODULE1[i]
        self.step_lbl.setText(t("les.step", i=i + 1, n=len(MODULE1)))
        self.step_title.setText(t(s.key + ".title"))
        self.body.setHtml(linkify(t(s.key + ".body")))
        self.expert_lbl.setText(t(s.key + ".expert"))
        self.expert_lbl.setVisible(level() == "expert")
        task = t(s.key + ".task") if s.check else ""
        self.task_lbl.setText(f"<b>{theme.label(t('les.task'))}:</b> {task}" if task else "")
        self.task_lbl.setVisible(bool(task))
        self.prev_btn.setEnabled(i > 0)
        self.next_btn.setEnabled(i < len(MODULE1) - 1)
        if apply_setup and s.setup and not self._anim:
            self.qubit = setup_state(s.setup)
            self.history = []
            self.sphere.clear_trail()
            self.hist.set_counts(None)
            self.result_lbl.setText("")
            self._refresh()
        self._update_done(event=None, initial=True)

    def _update_done(self, event: str | None, initial: bool = False) -> None:
        s = MODULE1[self.step]
        if not initial and s.check and s.check(self.qubit, event):
            self.done.add(self.step)
        ok = self.step in self.done
        self.done_lbl.setVisible(ok)
        self.next_btn.setObjectName("pulse" if ok else "")
        self.next_btn.style().unpolish(self.next_btn)
        self.next_btn.style().polish(self.next_btn)

    # ---- actions ------------------------------------------------------
    def apply_gate(self, name: str) -> None:
        if self._anim:
            return
        g = GATES[name]
        start = self.qubit.bloch()
        target = self.qubit.copy().apply(g)
        self.last_gate = name
        self.history.append(name)
        self._refresh_history()
        self.sphere.clear_trail()
        self.sphere.set_axis(g.axis, name)
        self._start_anim(lambda u: rotate_vector(start, g.axis, g.angle * u),
                         int(GATE_MS / _speed()), target, "gate")

    def measure(self) -> None:
        if self._anim:
            return
        start = self.qubit.bloch()
        q = self.qubit.copy()
        r = q.measure(self.rng)
        end = (0.0, 0.0, 1.0) if r == 0 else (0.0, 0.0, -1.0)
        self.sphere.clear_trail()
        color = theme.ZERO_TEXT if r == 0 else theme.ONE_TEXT
        self.result_lbl.setText(f"<span style='color:{color}'>{t('st.result', r=r)}</span>")
        self.history.append(f"M→{r}")
        self._refresh_history()
        self._start_anim(lambda u: slerp(start, end, u), int(MEASURE_MS / _speed()), q, "measure")

    def sample(self) -> None:
        if self._anim:
            return
        z, o = self.qubit.sample(1000, self.rng)
        self.hist.set_counts((z, o))
        self.result_lbl.setText(t("st.sample.result", z=z, o=o))
        self._update_done("sample")

    def reset(self) -> None:
        if self._anim:
            return
        self.qubit = Qubit.zero()
        self.history = []
        self.sphere.clear_trail()
        self.sphere.set_axis(None)
        self.hist.set_counts(None)
        self.result_lbl.setText("")
        self._refresh()
        self._update_done("reset")

    def _on_slider(self) -> None:
        if self._anim:
            return
        self.qubit = Qubit.from_angles(math.radians(self.theta.value()),
                                       math.radians(self.phi.value()))
        self.sphere.set_axis(None)
        self.sphere.set_vector(self.qubit.bloch(), keep_trail=True)
        self._refresh(sliders=False)
        self._update_done("slider")

    # ---- animation ----------------------------------------------------
    def _start_anim(self, path, ms: int, target: Qubit, event: str) -> None:
        self._anim = (path, ms / 1000.0, time.perf_counter(), target, event)
        self._set_busy(True)
        self._timer.start()

    def _tick(self) -> None:
        path, dur, t0, target, event = self._anim
        u = min(1.0, (time.perf_counter() - t0) / dur)
        e = 0.5 - 0.5 * math.cos(math.pi * u)  # ease in-out
        self.sphere.set_vector(path(e), keep_trail=True)
        if u >= 1.0:
            self._timer.stop()
            self._anim = None
            self.qubit = target
            self.sphere.set_axis(None)
            self._set_busy(False)
            self._refresh()
            self._update_done(event)

    def _set_busy(self, busy: bool) -> None:
        for w in (*self.gate_buttons.values(), self.reset_btn, self.measure_btn,
                  self.sample_btn, self.theta, self.phi):
            w.setEnabled(not busy)

    # ---- click to learn -------------------------------------------------
    def _explainable(self, w: QWidget, cid: str, action: bool = False) -> None:
        """Clicking ``w`` (right-click, or any click in explain mode) opens ``cid``'s card."""
        w.setProperty("concept", cid)
        w.setProperty("conceptAction", action)
        w.installEventFilter(self)
        if not action:
            w.setCursor(Qt.PointingHandCursor)
            if not w.toolTip():
                card = concepts.card(cid, language())
                w.setToolTip(f"<b>{card['title']}</b><br>{card['short']}<br><i>{t('hint.click')}</i>")

    def eventFilter(self, obj, ev) -> bool:  # noqa: N802 - Qt API
        cid = obj.property("concept") if hasattr(obj, "property") else None
        if not cid:
            return False
        et = ev.type()
        if et == QEvent.ContextMenu:
            return True
        if et in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick, QEvent.MouseButtonRelease):
            btn = ev.button()
            wants = btn == Qt.RightButton or (
                btn == Qt.LeftButton and (self.explain_mode or not obj.property("conceptAction")))
            if not wants:
                return False
            if et == QEvent.MouseButtonRelease:
                self.show_concept(cid, ev.globalPosition().toPoint())
            return True
        return False

    def show_concept(self, cid: str, pos: QPoint | None = None) -> None:
        if cid not in concepts.C:
            return
        if self.popup is None:
            self.popup = ConceptPopup(self)
            self.popup.action.connect(self.do_action)
            self.popup.levelChanged.connect(lambda _lv: self.refresh_level())
            self.popup.openGlossary.connect(self.glossaryRequested.emit)
        self.popup.show_concept(cid, pos or QCursor.pos())

    def do_action(self, a) -> None:
        kind, val = a
        if kind == "gate":
            self.apply_gate(val)
        elif kind == "state" and not self._anim:
            names = {"zero": (0, 0, 1), "one": (0, 0, -1), "plus": (1, 0, 0),
                     "minus": (-1, 0, 0), "plusi": (0, 1, 0), "minusi": (0, -1, 0)}
            end = names[val]
            start = self.qubit.bloch()
            target = Qubit.from_bloch(*end)
            self.sphere.clear_trail()
            self.sphere.set_axis(None)
            self._start_anim(lambda u: slerp(start, end, u), int(GATE_MS / _speed()), target, "slider")

    def set_explain_mode(self, on: bool) -> None:
        self.explain_mode = on
        if on:
            self.setCursor(Qt.WhatsThisCursor)
        else:
            self.unsetCursor()

    def refresh_level(self) -> None:
        self.expert_lbl.setVisible(level() == "expert")
        self._refresh(sliders=False)

    def _on_anchor(self, url) -> None:
        s = url.toString()
        if s.startswith("concept:"):
            self.show_concept(s.split(":", 1)[1], QCursor.pos())

    # ---- view ---------------------------------------------------------
    def _refresh_history(self) -> None:
        self.history_lbl.setText(" → ".join(self.history[-14:]) if self.history
                                 else f"<i>{t('ctl.history.empty')}</i>")

    def _refresh(self, sliders: bool = True) -> None:
        q = self.qubit
        self.sphere.set_vector(q.bloch())
        a, b = q.canonical()
        self.ket_lbl.setText(
            f"|ψ⟩ = <span style='color:{theme.ZERO_TEXT}'>{_c(a)}</span>|0⟩ + "
            f"<span style='color:{theme.ONE_TEXT}'>{_c(b)}</span>|1⟩")
        th, ph = q.angles()
        x, y, z = q.bloch()
        self.angles_lbl.setText(
            f"θ = {math.degrees(th):.1f}° · φ = {math.degrees(ph):.1f}° · "
            f"(x, y, z) = ({x:+.2f}, {y:+.2f}, {z:+.2f})")
        p0, p1 = q.probabilities()
        self.bars.set_probs(p0, p1)
        self._refresh_history()
        lv = level()
        self.ket_lbl.setVisible(lv != "basic")
        self.angles_lbl.setVisible(lv != "basic")
        self.plain_lbl.setVisible(lv == "basic")
        self.plain_lbl.setText(t("basic.prob", p0=_pct(p0), p1=_pct(p1)))
        self.expert_state.setVisible(lv == "expert")
        if lv == "expert":
            line = f"{t('expert.expect')}: ⟨X⟩ = {x:+.3f} · ⟨Y⟩ = {y:+.3f} · ⟨Z⟩ = {z:+.3f}"
            if self.last_gate:
                line += f"<br>{t('expert.lastgate')}: {self.last_gate} = {GATE_MATRIX[self.last_gate]}"
            self.expert_state.setText(line)
        if sliders:
            for s, v in ((self.theta, round(math.degrees(th))),
                         (self.phi, round(math.degrees(ph)) % 360)):
                s.blockSignals(True)
                s.setValue(v)
                s.blockSignals(False)
        self.theta_val.setText(f"{self.theta.value()}°")
        self.phi_val.setText(f"{self.phi.value()}°")


def _pct(x: float) -> str:
    v = round(x * 100, 1)
    return f"{v:.0f}" if abs(v - round(v)) < 1e-9 else f"{v:.1f}"


def _c(z: complex) -> str:
    re = 0.0 if abs(z.real) < 5e-4 else z.real
    im = 0.0 if abs(z.imag) < 5e-4 else z.imag
    if im == 0:
        return f"{re:.3f}"
    if re == 0:
        return f"{im:.3f}i"
    return f"({re:.3f}{'+' if im >= 0 else '−'}{abs(im):.3f}i)"
