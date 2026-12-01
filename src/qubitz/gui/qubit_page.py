"""Module 1 — the qubit and the Bloch sphere, with a guided lesson."""
from __future__ import annotations

import math
import time

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                               QSizePolicy, QSlider, QTextBrowser, QVBoxLayout, QWidget)

from ..core import GATES, Qubit, rotate_vector, slerp
from ..core.lessons import MODULE1, setup_state
from ..i18n import t
from . import theme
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


class QubitPage(QWidget):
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
        hint = _label(t("sphere.hint"), "muted")
        hint.setAlignment(Qt.AlignCenter)
        left.addWidget(hint)

        left.addWidget(_label(t("ctl.gates"), "h2"))
        gates_row = QHBoxLayout()
        self.gate_buttons: dict[str, QPushButton] = {}
        for name in GATES:
            b = QPushButton(name)
            b.setObjectName("gate")
            b.setToolTip(t("gate." + name))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, n=name: self.apply_gate(n))
            gates_row.addWidget(b)
            self.gate_buttons[name] = b
        gates_row.addStretch(1)
        self.reset_btn = QPushButton(theme.label(t("ctl.reset")))
        self.reset_btn.setCursor(Qt.PointingHandCursor)
        self.reset_btn.clicked.connect(self.reset)
        gates_row.addWidget(self.reset_btn)
        left.addLayout(gates_row)

        hist_row = QHBoxLayout()
        hist_row.addWidget(_label(t("ctl.history"), "muted", wrap=False))
        self.history_lbl = _label("", None)
        hist_row.addWidget(self.history_lbl, 1)
        left.addLayout(hist_row)

        left.addWidget(_label(t("ctl.angles"), "h2"))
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
        grid.addWidget(_label(t("ctl.theta"), wrap=False), 0, 0)
        grid.addWidget(self.theta, 0, 1)
        grid.addWidget(self.theta_val, 0, 2)
        grid.addWidget(_label(t("ctl.phi"), wrap=False), 1, 0)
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
        self.body.setOpenExternalLinks(True)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Ignored)
        self.body.setMinimumHeight(110)
        self.body.document().setDefaultStyleSheet(
            f"p {{ margin: 0 0 8px 0; line-height: 140%; }} b {{ color: {theme.TEXT}; }}"
            f"li {{ margin-bottom: 4px; }}")
        les.addWidget(self.body, 1)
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
        st.addWidget(_label(t("st.title"), "h2"))
        self.ket_lbl = _label("", "ket")
        self.ket_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        st.addWidget(self.ket_lbl)
        self.angles_lbl = _label("", "muted")
        st.addWidget(self.angles_lbl)
        st.addWidget(_label(t("st.prob"), None))
        self.bars = ProbBars()
        st.addWidget(self.bars)
        self.hist = Histogram()
        self.hist.empty_text = t("st.sample.empty")
        btns = QHBoxLayout()
        self.measure_btn = QPushButton(theme.label(t("st.measure")))
        self.measure_btn.setObjectName("primary")
        self.sample_btn = QPushButton(theme.label(t("st.sample")))
        for b in (self.measure_btn, self.sample_btn):
            b.setCursor(Qt.PointingHandCursor)
        self.measure_btn.clicked.connect(self.measure)
        self.sample_btn.clicked.connect(self.sample)
        btns.addWidget(self.measure_btn)
        btns.addWidget(self.sample_btn)
        st.addLayout(btns)
        out = QHBoxLayout()
        self.result_lbl = _label("", "result")
        self.result_lbl.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        out.addWidget(self.result_lbl, 1)
        out.addWidget(self.hist, 1)
        st.addLayout(out, 1)
        right.addWidget(st_card, 1)

        root.addLayout(right, 3)

    # ---- lesson -------------------------------------------------------
    def _show_step(self, i: int, apply_setup: bool = True) -> None:
        i = max(0, min(len(MODULE1) - 1, i))
        self.step = i
        s = MODULE1[i]
        self.step_lbl.setText(t("les.step", i=i + 1, n=len(MODULE1)))
        self.step_title.setText(t(s.key + ".title"))
        self.body.setHtml(t(s.key + ".body"))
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
        self.history.append(name)
        self._refresh_history()
        self.sphere.clear_trail()
        self.sphere.set_axis(g.axis, name)
        self._start_anim(lambda u: rotate_vector(start, g.axis, g.angle * u), GATE_MS,
                         target, "gate")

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
        self._start_anim(lambda u: slerp(start, end, u), MEASURE_MS, q, "measure")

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
        if sliders:
            for s, v in ((self.theta, round(math.degrees(th))),
                         (self.phi, round(math.degrees(ph)) % 360)):
                s.blockSignals(True)
                s.setValue(v)
                s.blockSignals(False)
        self.theta_val.setText(f"{self.theta.value()}°")
        self.phi_val.setText(f"{self.phi.value()}°")


def _c(z: complex) -> str:
    re = 0.0 if abs(z.real) < 5e-4 else z.real
    im = 0.0 if abs(z.imag) < 5e-4 else z.imag
    if im == 0:
        return f"{re:.3f}"
    if re == 0:
        return f"{im:.3f}i"
    return f"({re:.3f}{'+' if im >= 0 else '−'}{abs(im):.3f}i)"
