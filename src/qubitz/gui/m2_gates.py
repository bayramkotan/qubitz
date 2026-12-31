"""Module 2 — quantum gates: every gate is a matrix; watch matrix × vector."""
from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QCheckBox, QComboBox, QSlider

from ..core import Qubit, rotate_vector
from ..core.qubit import Gate, rotation_gate
from ..core.register import ONE_QUBIT
from . import theme
from .anim import stepped
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label
from .viz import MatrixView, PathDiagram

GATE_MS = 700
EXTRA = {"S†": ("SDG", (0.0, 0.0, 1.0), -math.pi / 2), "T†": ("TDG", (0.0, 0.0, 1.0), -math.pi / 4)}


def _bloch(q):
    return q.bloch()


class GatesPage(ModulePage):
    steps = [
        Step("m2.s1", lambda s, e: e == "gate", "zero"),
        Step("m2.s2", lambda s, e: e == "gate" and s["hist"][-2:] == ["X", "X"], "zero"),
        Step("m2.s3", lambda s, e: e == "gate" and s["z"] < -0.99
             and not {"X", "Y"} & set(s["hist"]) and not any(h.startswith("R") for h in s["hist"]), "zero"),
        Step("m2.s4", lambda s, e: e == "gate" and abs(s["p1"] - 0.25) < 0.01, "zero"),
        Step("m2.s5", lambda s, e: e == "gate" and s["y"] < -0.99, "plus"),
        Step("m2.s6", None, None),
    ]

    def build(self) -> None:
        self.qubit = Qubit.zero()
        self.hist: list[str] = []
        self.sphere = BlochSphere()
        self.sphere.conceptClicked.connect(self.show_concept)
        self.stage.addWidget(self.sphere, 1)
        hint = label(self.text("m2.hint"), "muted")
        hint.setAlignment(Qt.AlignCenter)
        self.stage.addWidget(hint)
        self.heading(self.stage, self.text("m2.palette"), "gate")
        gates = [self.button(n, lambda _=False, n=n: self.apply_gate(n), n, gate=True,
                             tip=self.text("gate." + n)) for n in ("X", "Y", "Z", "H", "S", "T")]
        gates += [self.button(n, lambda _=False, n=n: self.apply_gate(n), "phase", gate=True)
                  for n in EXTRA]
        self.stage.addLayout(self.row(*gates))
        self.heading(self.stage, self.text("m2.rot"), "rotation")
        self.axis = QComboBox()
        for a in ("Rx", "Ry", "Rz"):
            self.axis.addItem(a, a)
        self.axis.setCurrentIndex(1)
        self._explainable(self.axis, "rotation", action=True)
        self.angle = QSlider(Qt.Horizontal)
        self.angle.setRange(-180, 180)
        self.angle.setValue(60)
        self.angle_lbl = label("", wrap=False)
        self.angle_lbl.setMinimumWidth(56)
        self.angle.valueChanged.connect(lambda v: self.angle_lbl.setText(f"{v}°"))
        self.angle_lbl.setText("60°")
        self._explainable(self.angle, "rotation", action=True)
        ang = label(self.text("m2.angle"), wrap=False)
        apply_b = self.button(self.text("m2.apply"), self._apply_rot, "rotation", primary=True)
        r = self.row(self.axis, ang, stretch_end=False)
        r.addWidget(self.angle, 1)
        r.addWidget(self.angle_lbl)
        r.addWidget(apply_b)
        self.stage.addLayout(r)
        self.step_box = QCheckBox(self.text("anim.stepmode"))
        self._explainable(self.step_box, "rotation", action=True)
        self.stage.addWidget(self.step_box)
        self.hist_lbl = label("", "muted")
        self._explainable(self.hist_lbl, "history")
        self.stage.addLayout(self.row(
            self.button(self.text("ui.reset0"), self.reset, "ket0"),
            self.button(self.text("ui.plus"), lambda: self._set(Qubit(1, 1)), "ketplus")))
        self.stage.addWidget(self.hist_lbl)

        lay = self.panel(self.text("m2.mv"), "matvec")
        self.mv = MatrixView()
        self._explainable(self.mv, "matvec")
        lay.addWidget(self.mv)
        self.f0 = label("", "muted")
        self.f1 = label("", "muted")
        lay.addWidget(self.f0)
        lay.addWidget(self.f1)
        self.step_btn = self.button(self.text("m2.step"), self._replay, "matvec")
        lay.addLayout(self.row(self.step_btn))
        self.ket = label("", "ket")
        self._explainable(self.ket, "ket")
        lay.addWidget(self.ket)
        lay3 = self.panel(self.text("m2.int.title"), "interference")
        self.paths = PathDiagram()
        self.paths.cancel_text = self.text("m2.int.cancel")
        self._explainable(self.paths, "interference")
        lay3.addWidget(self.paths)
        self.int_text = label(self.text("m2.int.text0"))
        lay3.addWidget(self.int_text)
        self.z_box = QCheckBox(self.text("m2.int.z"))
        self.z_box.toggled.connect(self._z_toggled)
        self._explainable(self.z_box, "phase", action=True)
        lay3.addWidget(self.z_box)
        self._row_timer = QTimer(self)
        self._row_timer.setSingleShot(True)
        self._refresh(None, None)

    # ---- state ----------------------------------------------------------
    def snapshot(self):
        x, y, z = self.qubit.bloch()
        return {"x": x, "y": y, "z": z, "p1": self.qubit.probabilities()[1], "hist": list(self.hist)}

    def setup(self, name) -> None:
        if name == "zero":
            self._set(Qubit.zero())
        elif name == "plus":
            self._set(Qubit(1, 1))

    def _set(self, q: Qubit) -> None:
        if self.anim.busy:
            return
        self.qubit = q
        self.hist = []
        self.sphere.clear_trail()
        self.sphere.set_vector(q.bloch())
        self._refresh(None, None)

    def reset(self) -> None:
        self._set(Qubit.zero())

    def apply_gate(self, name: str) -> None:
        if name in EXTRA:
            key, axis, ang = EXTRA[name]
            g = Gate(name, ONE_QUBIT[key], axis, ang)
        else:
            from ..core import GATES
            g = GATES[name]
        self._run(g, name)

    def _apply_rot(self) -> None:
        kind = self.axis.currentData()
        deg = self.angle.value()
        g = rotation_gate(kind, math.radians(deg))
        self._run(g, f"{kind}({deg}°)")

    def _run(self, g: Gate, label_: str) -> None:
        if self.anim.busy:
            return
        start = self.qubit.bloch()
        vin = tuple(self.qubit.state)
        target = self.qubit.copy().apply(g)
        self.hist.append(label_)
        self.sphere.clear_trail()
        self.sphere.set_axis(g.axis, label_.split("(")[0])

        steps = max(1, round(abs(g.angle) / (math.pi / 4)))
        slow = self.step_box.isChecked() and steps > 1

        def frame(u):
            caption = ""
            if slow:
                u, i = stepped(u, steps)
                caption = self.text("anim.step", i=i, n=steps)
            self.sphere.set_sweep(start, g.axis, g.angle * u, caption)
            self.sphere.set_vector(rotate_vector(start, g.axis, g.angle * u), keep_trail=True)

        def done():
            self.qubit = target
            self.sphere.set_axis(None)
            self._refresh(g, vin)
            self.notify("gate")
        if slow:
            self.anim.run(steps * 700, frame, done, ease=False)
        else:
            self.anim.run(GATE_MS, frame, done)

    def _z_toggled(self, on: bool) -> None:
        self.paths.set_z(on)
        self.int_text.setText(self.text("m2.int.text1" if on else "m2.int.text0"))

    # ---- view -----------------------------------------------------------
    def _refresh(self, g, vin) -> None:
        self.sphere.set_vector(self.qubit.bloch())
        self.hist_lbl.setText(self.text("ui.history") + " " + (" → ".join(self.hist[-12:]) or self.text("ui.none")))
        a, b = self.qubit.canonical()
        self.ket.setText(f"|ψ⟩ = <span style='color:{theme.ZERO_TEXT}'>{_f(a)}</span>|0⟩ + "
                         f"<span style='color:{theme.ONE_TEXT}'>{_f(b)}</span>|1⟩")
        if g is None:
            self.last = None
            self.mv.set_data("I", np.eye(2), tuple(self.qubit.state), tuple(self.qubit.state))
            self.f0.setText("")
            self.f1.setText("")
            self.step_btn.setEnabled(False)
            return
        name = g.name if len(g.name) <= 3 else g.name[:2]
        self.last = (name, g.matrix, vin, tuple(self.qubit.state))
        self.mv.set_data(*self.last)
        self.f0.setText(self.text("m2.formula0") + " " + self.mv.formula(0))
        self.f1.setText(self.text("m2.formula1") + " " + self.mv.formula(1))
        self.step_btn.setEnabled(True)

    def _replay(self) -> None:
        if not self.last:
            return
        self.mv.set_data(*self.last, row=0)
        self.f0.setVisible(True)
        self.f1.setVisible(False)
        QTimer.singleShot(int(1300 / max(0.25, _speed())), lambda: (self.mv.set_data(*self.last, row=1),
                                                                    self.f1.setVisible(True)))
        QTimer.singleShot(int(2600 / max(0.25, _speed())), lambda: self.mv.set_data(*self.last))


def _speed():
    from .module_base import speed
    return speed()


def _f(z: complex) -> str:
    re_ = 0.0 if abs(z.real) < 5e-4 else z.real
    im_ = 0.0 if abs(z.imag) < 5e-4 else z.imag
    if im_ == 0:
        return f"{re_:.3f}"
    if re_ == 0:
        return f"{im_:.3f}i"
    return f"({re_:.3f}{'+' if im_ >= 0 else '−'}{abs(im_):.3f}i)"
