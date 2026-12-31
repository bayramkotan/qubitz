"""Module 3 — measurement: choose the axis, see shots converge to the probability."""
from __future__ import annotations

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton, QSlider

from ..core import GATES, Qubit, rotate_vector, slerp
from . import theme
from .anim import AmpSquare, CoinFlip
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label
from .viz import CountBars, LinePlot

AXES = {"Z": ((0, 0, 1), ("0", "1"), ("|0⟩", "|1⟩")),
        "X": ((1, 0, 0), ("+", "−"), ("|+⟩", "|−⟩")),
        "Y": ((0, 1, 0), ("+i", "−i"), ("|+i⟩", "|−i⟩"))}
_R = 1 / np.sqrt(2)
BASIS_VECTORS = {"Z": (np.array([1, 0], complex), np.array([0, 1], complex)),
                 "X": (np.array([_R, _R], complex), np.array([_R, -_R], complex)),
                 "Y": (np.array([_R, 1j * _R], complex), np.array([_R, -1j * _R], complex))}
SHOTS = [10, 30, 100, 300, 1000, 3000, 5000, 10000]


class MeasurePage(ModulePage):
    steps = [
        Step("m3.s1", lambda s, e: e == "measure" and s["basis"] == "Z", "plus"),
        Step("m3.s2", lambda s, e: e == "measure" and s["basis"] == "X", "plus"),
        Step("m3.s3", lambda s, e: e == "sample" and s["shots"] >= 5000, "plus"),
        Step("m3.s4", lambda s, e: e == "sample" and s["basis"] == "X" and abs(s["z"]) > 0.99, "zero"),
        Step("m3.s5", None, None),
    ]

    def build(self) -> None:
        self.qubit = Qubit(1, 1)
        self.basis = "Z"
        self.rng = np.random.default_rng()
        self.shots = 1000
        self.sphere = BlochSphere()
        self.sphere.conceptClicked.connect(self.show_concept)
        self.stage.addWidget(self.sphere, 1)
        self.heading(self.stage, self.text("m3.basis"), "basis")
        self.basis_btns = {}
        bs = []
        for key in AXES:
            b = QPushButton(self.text("m3." + key.lower()))
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self.set_basis(k))
            self._explainable(b, "basis", action=True)
            self.basis_btns[key] = b
            bs.append(b)
        self.stage.addLayout(self.row(*bs))
        self.heading(self.stage, self.text("m3.gates"), "gate")
        prep = [self.button(n, lambda _=False, n=n: self.apply_gate(n), n, gate=True,
                            tip=self.text("gate." + n)) for n in ("X", "H", "S", "Z")]
        prep += [self.button(self.text("ui.reset0"), lambda: self._set(Qubit.zero()), "ket0"),
                 self.button(self.text("ui.plus"), lambda: self._set(Qubit(1, 1)), "ketplus")]
        self.stage.addLayout(self.row(*prep))

        lay = self.panel(self.text("ui.state"), "probability")
        self.prob_lbl = label("", "ket")
        self._explainable(self.prob_lbl, "basis")
        lay.addWidget(self.prob_lbl)
        self.meas_b = self.button(self.text("ui.measure"), self.measure, "measurement", primary=True)
        self.samp_b = self.button(self.text("ui.sample"), self.sample, "shots")
        lay.addLayout(self.row(self.meas_b, self.samp_b))
        self.coin = CoinFlip()
        self.coin.ready_text = self.text("anim.coin.ready")
        self._explainable(self.coin, "measurement")
        lay.addWidget(self.coin)
        self.result = label("", "result")
        self._explainable(self.result, "collapse")
        lay.addWidget(self.result)
        self.shots_sl = QSlider(Qt.Horizontal)
        self.shots_sl.setRange(0, len(SHOTS) - 1)
        self.shots_sl.setValue(SHOTS.index(1000))
        self.shots_lbl = label("", wrap=False)
        self.shots_sl.valueChanged.connect(self._shots_changed)
        self._explainable(self.shots_sl, "shots", action=True)
        r = self.row(label(self.text("ui.shots"), wrap=False), stretch_end=False)
        r.addWidget(self.shots_sl, 1)
        r.addWidget(self.shots_lbl)
        lay.addLayout(r)
        self.bars = CountBars()
        self.bars.empty_text = self.text("st.sample.empty")
        self._explainable(self.bars, "histogram")
        lay.addWidget(self.bars)
        lay_a = self.panel(self.text("anim.amp.title"), "amplitude")
        lay_a.addWidget(self.muted(self.text("anim.amp.hint")))
        self.amp = AmpSquare()
        self.amp.sum_text = self.text("anim.amp.sum")
        self.amp.phase_text = self.text("anim.amp.phase")
        self._explainable(self.amp, "amplitude")
        lay_a.addWidget(self.amp)
        lay_a.addLayout(self.row(self.button(self.text("anim.amp.replay"), self.amp.play, "probability")))
        lay2 = self.panel(self.text("m3.conv"), "shots")
        self.plot = LinePlot()
        self.plot.log_x = True
        self._explainable(self.plot, "shots")
        lay2.addWidget(self.plot)
        self._shots_changed()
        self.set_basis("Z")

    def snapshot(self):
        x, y, z = self.qubit.bloch()
        return {"basis": self.basis, "shots": self.shots, "z": z, "x": x}

    def setup(self, name) -> None:
        if name == "zero":
            self._set(Qubit.zero())
        elif name == "plus":
            self._set(Qubit(1, 1))
        self.set_basis("Z")

    def reset(self) -> None:
        self._set(Qubit.zero())

    def _set(self, q: Qubit) -> None:
        if self.anim.busy:
            return
        self.qubit = q
        self.sphere.clear_trail()
        self.sphere.set_vector(q.bloch())
        self.bars.set_counts(None)
        self.plot.set_series([])
        self.result.setText("")
        self._refresh()

    def set_basis(self, key: str) -> None:
        self.basis = key
        for k, b in self.basis_btns.items():
            b.setChecked(k == key)
        axis = AXES[key][0]
        self.sphere.set_axis(axis, key)
        self.bars.set_counts(None)
        self.plot.set_series([])
        self.result.setText("")
        self._refresh(play=True)

    def _p_plus(self) -> float:
        n = AXES[self.basis][0]
        r = self.qubit.bloch()
        return (1 + sum(a * b for a, b in zip(r, n))) / 2

    def _refresh(self, play: bool = False, coin: bool = True) -> None:
        p = self._p_plus()
        a, b = AXES[self.basis][1]
        if coin and not self.coin.busy:
            self.coin.set_odds(p, (a, b))
        v0, v1 = BASIS_VECTORS[self.basis]
        st = np.asarray(self.qubit.state, complex)
        c0, c1 = complex(np.vdot(v0, st)), complex(np.vdot(v1, st))
        ref = c0 if abs(c0) > 1e-9 else c1
        g = ref / abs(ref)               # drop the global phase
        c0, c1 = c0 / g, c1 / g
        k0, k1 = AXES[self.basis][2]
        self.amp.set_amps([(k0, c0, theme.ZERO, theme.ZERO_TEXT),
                           (k1, c1, theme.ONE, theme.ONE_TEXT)], play=play)
        self.prob_lbl.setText(
            f"P(<span style='color:{theme.ZERO_TEXT}'>{a}</span>) = {p * 100:.1f}%   "
            f"P(<span style='color:{theme.ONE_TEXT}'>{b}</span>) = {(1 - p) * 100:.1f}%")

    def _shots_changed(self) -> None:
        self.shots = SHOTS[self.shots_sl.value()]
        self.shots_lbl.setText(f"{self.shots:,}".replace(",", "."))

    def apply_gate(self, name: str) -> None:
        if self.anim.busy:
            return
        g = GATES[name]
        start = self.qubit.bloch()
        target = self.qubit.copy().apply(g)
        axis_keep = AXES[self.basis][0]

        def frame(u):
            self.sphere.set_sweep(start, g.axis, g.angle * u, name)
            self.sphere.set_vector(rotate_vector(start, g.axis, g.angle * u), keep_trail=True)

        def done():
            self.qubit = target
            self.sphere.set_axis(axis_keep, self.basis)
            self.sphere.sweep = None
            self.bars.set_counts(None)
            self.plot.set_series([])
            self._refresh(play=True)
            self.notify("gate")
        self.sphere.clear_trail()
        self.anim.run(600, frame, done)

    def measure(self) -> None:
        if self.anim.busy or self.coin.busy:
            return
        p = self._p_plus()
        plus = self.rng.random() < p
        n = AXES[self.basis][0]
        end = tuple(c if plus else -c for c in n)
        start = self.qubit.bloch()
        target = Qubit.from_bloch(*end)
        lab = AXES[self.basis][1][0 if plus else 1]
        ket = AXES[self.basis][2][0 if plus else 1]
        color = theme.ZERO_TEXT if plus else theme.ONE_TEXT
        self.result.setText("")
        self.sphere.clear_trail()

        def frame(u):
            self.sphere.set_vector(slerp(start, end, u), keep_trail=True)

        def done():
            self.qubit = target
            self._refresh(coin=False)
            self.notify("measure")

        def landed():
            self.result.setText(f"<span style='color:{color}'>{self.text('m3.result', r=lab, k=ket)}</span>")
            self.anim.run(380, frame, done)
        self.coin.flip(0 if plus else 1, landed)

    def sample(self) -> None:
        if self.anim.busy:
            return
        p = self._p_plus()
        n = self.shots
        outcomes = self.rng.random(n) < p
        plus = int(outcomes.sum())
        a, b = AXES[self.basis][1]
        self.bars.set_counts({a: plus, b: n - plus}, {a: p, b: 1 - p})
        run = np.cumsum(outcomes) / np.arange(1, n + 1)
        idx = sorted({int(round(v)) for v in np.geomspace(1, n, 220)})
        series = [(i, float(run[i - 1])) for i in idx]
        self.plot.set_series([(f"{self.text('m3.freq')} ({a})", theme.ZERO, series, False),
                              (self.text("m3.theory"), theme.MUTED, [(1, p), (n, p)], True)],
                             self.text("m3.xlabel"))
        self.notify("sample")


__all__ = ["MeasurePage"]
