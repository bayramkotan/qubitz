"""Module 7 — noise and decoherence: T1 and T2 shrink the arrow."""
from __future__ import annotations

import math

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QSlider

from ..core.register import decohere
from ..i18n import t
from . import theme
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label, speed
from .viz import LinePlot

T_MAX = 600


def _len(v):
    return math.sqrt(sum(c * c for c in v))


class NoisePage(ModulePage):
    steps = [
        Step("m7.s1", lambda s, e: e == "time" and s["start"] == "plus" and s["r"] < 0.5, "plus"),
        Step("m7.s2", lambda s, e: e == "time" and s["start"] == "one" and s["z"] > 0.8, "one"),
        Step("m7.s3", lambda s, e: e == "time" and s["start"] == "plus" and s["t2"] < s["t1"] / 2
             and s["t"] > 0, "plus"),
        Step("m7.s4", None, None),
    ]

    def build(self) -> None:
        self.start = "plus"
        self.v0 = (1.0, 0.0, 0.0)
        self.sphere = BlochSphere()
        self.sphere.conceptClicked.connect(
            lambda cid, pos: self.show_concept("reduced" if cid in ("arrow", "bloch") else cid, pos))
        self.stage.addWidget(self.sphere, 1)
        self.len_lbl = label("", "ket")
        self._explainable(self.len_lbl, "reduced")
        self.stage.addWidget(self.len_lbl)
        self.stage.addLayout(self.row(
            self.button(t("ui.reset0"), lambda: self.prepare("zero"), "ket0"),
            self.button(t("ui.one"), lambda: self.prepare("one"), "ket1"),
            self.button(t("ui.plus"), lambda: self.prepare("plus"), "ketplus")))
        self.t1 = self._slider(1, 400, 200, "m7.t1", "t1")
        self.t2 = self._slider(1, 800, 60, "m7.t2", "t2")
        self.time = self._slider(0, T_MAX, 0, "m7.time", "decoherence")
        self.clip_lbl = label("", "muted")
        self.stage.addWidget(self.clip_lbl)
        self.play_b = self.button(t("ui.play"), self.play, "decoherence", primary=True)
        self.stage.addLayout(self.row(self.play_b))
        lay = self.panel(t("m7.plot"), "decoherence")
        self.plot = LinePlot(ymin=-1, ymax=1)
        self._explainable(self.plot, "decoherence")
        lay.addWidget(self.plot)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._update()

    def _slider(self, lo, hi, val, key, concept) -> QSlider:
        s = QSlider(Qt.Horizontal)
        s.setRange(lo, hi)
        s.setValue(val)
        val_lbl = label("", wrap=False)
        val_lbl.setMinimumWidth(70)
        name = label(t(key), wrap=False)
        name.setMinimumWidth(150)
        self._explainable(name, concept)
        self._explainable(s, concept, action=True)
        s.valueChanged.connect(lambda v: (val_lbl.setText(f"{v} {t('m7.us')}"), self._update()))
        val_lbl.setText(f"{val} {t('m7.us')}")
        r = self.row(name, stretch_end=False)
        r.addWidget(s, 1)
        r.addWidget(val_lbl)
        self.stage.addLayout(r)
        return s

    def _params(self):
        t1, t2 = self.t1.value(), self.t2.value()
        clipped = t2 > 2 * t1
        return t1, min(t2, 2 * t1), clipped

    def prepare(self, which: str) -> None:
        self.start = which
        self.v0 = {"zero": (0.0, 0.0, 1.0), "one": (0.0, 0.0, -1.0), "plus": (1.0, 0.0, 0.0)}[which]
        self.time.blockSignals(True)
        self.time.setValue(0)
        self.time.blockSignals(False)
        self.sphere.clear_trail()
        self._update()

    def play(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
            self.play_b.setText(t("ui.play"))
            return
        if self.time.value() >= T_MAX:
            self.time.setValue(0)
        self.sphere.clear_trail()
        self.play_b.setText(t("ui.pause"))
        self._timer.start(30)

    def _tick(self) -> None:
        v = self.time.value() + max(1, int(round(4 * speed())))
        if v >= T_MAX:
            v = T_MAX
            self._timer.stop()
            self.play_b.setText(t("ui.play"))
        self.time.setValue(v)

    def _update(self) -> None:
        t1, t2, clipped = self._params()
        tt = self.time.value()
        v = decohere(self.v0, tt, t1, t2)
        self.sphere.set_vector(v, keep_trail=tt > 0)
        self.len_lbl.setText(t("m7.len", r=_len(v)))
        self.clip_lbl.setText(t("m7.t2clip") if clipped else "")
        xs = [(s, decohere(self.v0, s, t1, t2)) for s in range(0, T_MAX + 1, 5)]
        self.plot.set_series([("⟨X⟩", theme.ZERO, [(s, p[0]) for s, p in xs], False),
                              ("⟨Z⟩", theme.ONE, [(s, p[2]) for s, p in xs], False),
                              ("|r|", theme.MUTED, [(s, _len(p)) for s, p in xs], True)],
                             f"{t('m7.time')} ({t('m7.us')})", marker_x=tt)
        if tt > 0:
            self.notify("time")

    def snapshot(self):
        t1, t2, _ = self._params()
        v = decohere(self.v0, self.time.value(), t1, t2)
        return {"start": self.start, "r": _len(v), "z": v[2], "t1": t1, "t2": t2, "t": self.time.value()}

    def setup(self, name) -> None:
        if name in ("plus", "one", "zero"):
            self.prepare(name)

    def reset(self) -> None:
        self.prepare("zero")
