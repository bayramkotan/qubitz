"""Module 4 — entanglement: two qubits, CNOT, Bell states, arrows that vanish."""
from __future__ import annotations

import numpy as np
from PySide6.QtWidgets import QGridLayout

from ..core.register import Register
from . import theme
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label
from .viz import AmpBars, CountBars


def _p(s, lab):
    return s["probs"][int(lab, 2)]


class EntanglePage(ModulePage):
    steps = [
        Step("m4.s1", lambda s, e: e == "gate" and abs(s["pA1"] - 0.5) < 1e-6 and not s["ent"], "zero"),
        Step("m4.s2", lambda s, e: e == "gate" and s["ent"] and abs(_p(s, "00") - 0.5) < 1e-6
             and abs(_p(s, "11") - 0.5) < 1e-6, None),
        Step("m4.s3", lambda s, e: e == "sample" and s["ent"], "bell"),
        Step("m4.s4", lambda s, e: e == "measureA" and s["was_ent"], "bell"),
        Step("m4.s5", lambda s, e: e == "gate" and abs(_p(s, "01") - 0.5) < 1e-6
             and abs(_p(s, "10") - 0.5) < 1e-6, "zero"),
        Step("m4.s6", None, None),
    ]

    def build(self) -> None:
        self.reg = Register(2)
        self.rng = np.random.default_rng()
        self.was_ent = False
        self.heading(self.stage, self.text("m4.spheres"), "reduced")
        sp = QGridLayout()
        self.sA = BlochSphere(compact=True, title="A")
        self.sB = BlochSphere(compact=True, title="B")
        for i, s in enumerate((self.sA, self.sB)):
            s.conceptClicked.connect(lambda _cid, pos: self.show_concept("reduced", pos))
            sp.addWidget(s, 0, i)
        self.stage.addLayout(sp, 1)
        self.ent_lbl = label("", "muted")
        self._explainable(self.ent_lbl, "entanglement")
        self.stage.addWidget(self.ent_lbl)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        for r, (q, key) in enumerate(((0, "m4.q0"), (1, "m4.q1"))):
            grid.addWidget(label(f"<b>{self.text(key)}</b>", wrap=False), r, 0)
            for c, g in enumerate(("H", "X", "Z")):
                grid.addWidget(self.button(g, lambda _=False, g=g, q=q: self.gate1(g, q), g, gate=True,
                                           tip=self.text("gate." + g)), r, c + 1)
        grid.setColumnStretch(4, 1)
        self.stage.addLayout(grid)
        self.stage.addLayout(self.row(
            self.button(self.text("m4.cnot"), lambda: self.cnot(0, 1), "cnot", primary=True),
            self.button(self.text("m4.cnot10"), lambda: self.cnot(1, 0), "cnot"),
            self.button(self.text("ui.reset0").replace("|0⟩", "|00⟩"), self.reset, "tensor")))
        self.hist_lbl = label("", "muted")
        self._explainable(self.hist_lbl, "circuit")
        self.stage.addWidget(self.hist_lbl)
        self.hist: list[str] = []

        lay = self.panel(self.text("m4.amps"), "tensor")
        self.amps = AmpBars()
        self._explainable(self.amps, "tensor")
        lay.addWidget(self.amps)
        self.ket = label("", "ket")
        self._explainable(self.ket, "ket")
        lay.addWidget(self.ket)
        lay2 = self.panel(self.text("m4.joint"), "entanglement")
        lay2.addLayout(self.row(
            self.button(self.text("m4.measA"), lambda: self.measure(0), "measurement", primary=True),
            self.button(self.text("m4.measB"), lambda: self.measure(1), "measurement"),
            self.button(self.text("st.sample"), self.sample, "shots")))
        self.result = label("", "result")
        self._explainable(self.result, "collapse")
        lay2.addWidget(self.result)
        self.counts = CountBars()
        self.counts.empty_text = self.text("st.sample.empty")
        self._explainable(self.counts, "histogram")
        lay2.addWidget(self.counts)
        self._refresh()

    # ---- state ----------------------------------------------------------
    def _ent(self, reg=None) -> bool:
        reg = reg or self.reg
        return reg.purity_of(0) < 0.999

    def snapshot(self):
        return {"probs": list(self.reg.probabilities()), "ent": self._ent(), "was_ent": self.was_ent,
                "pA1": self.reg.qubit_probability_one(0)}

    def setup(self, name) -> None:
        if name == "zero":
            self.reset()
        elif name == "bell":
            self.reset()
            self.reg.apply("H", 0).cnot(0, 1)
            self.hist = ["H(A)", "CNOT"]
            self._refresh()

    def reset(self) -> None:
        self.reg = Register(2)
        self.hist = []
        self.counts.set_counts(None)
        self.result.setText("")
        self._refresh()

    def apply_gate(self, name: str) -> None:
        self.gate1(name, 0)

    def gate1(self, g: str, q: int) -> None:
        self._animate(lambda r: r.apply(g, q), f"{g}({'AB'[q]})")

    def cnot(self, c: int, t: int) -> None:
        self._animate(lambda r: r.cnot(c, t), "CNOT" if c == 0 else "CNOT(B→A)")

    def _animate(self, op, name) -> None:
        if self.anim.busy:
            return
        before = [self.reg.reduced_bloch(q) for q in (0, 1)]
        new = op(self.reg.copy())
        after = [new.reduced_bloch(q) for q in (0, 1)]
        old_amps = self.reg.state.copy()

        def frame(u):
            for s, a, b in ((self.sA, before[0], after[0]), (self.sB, before[1], after[1])):
                s.set_vector(tuple(x + (y - x) * u for x, y in zip(a, b)))
            mix = old_amps * (1 - u) + new.state * u
            self.amps.set_state(self.reg.labels(), mix)

        def done():
            self.reg = new
            self.hist.append(name)
            self.counts.set_counts(None)
            self._refresh()
            self.notify("gate")
        self.anim.run(650, frame, done)

    def measure(self, q: int) -> None:
        if self.anim.busy:
            return
        self.was_ent = self._ent()
        r = self.reg.measure(q, self.rng)
        other = 1 - q
        p_other = self.reg.qubit_probability_one(other)
        msg = f"{'AB'[q]} = {r}"
        if p_other in (0.0, 1.0) or abs(p_other - round(p_other)) < 1e-9:
            msg += f" → {'AB'[other]} = {int(round(p_other))}"
        self.result.setText(f"<span style='color:{theme.ZERO_TEXT if r == 0 else theme.ONE_TEXT}'>{msg}</span>")
        self.hist.append(f"M({'AB'[q]})→{r}")
        self._refresh()
        self.notify("measureA" if q == 0 else "measureB")

    def sample(self) -> None:
        c = self.reg.sample(1000, self.rng)
        probs = self.reg.probabilities()
        self.counts.set_counts(c, {lab: float(p) for lab, p in zip(self.reg.labels(), probs)})
        self.notify("sample")

    def _refresh(self) -> None:
        self.sA.set_vector(self.reg.reduced_bloch(0))
        self.sB.set_vector(self.reg.reduced_bloch(1))
        self.amps.set_state(self.reg.labels(), self.reg.state)
        self.ket.setText("|ψ⟩ = " + self.reg.ket())
        self.ent_lbl.setText(self.text("m4.ent") if self._ent() else self.text("m4.notent"))
        self.hist_lbl.setText(self.text("ui.history") + " " + (" → ".join(self.hist[-10:]) or self.text("ui.none")))
