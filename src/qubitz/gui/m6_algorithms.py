"""Module 6 — algorithms: Deutsch, Grover search, teleportation, step by step."""
from __future__ import annotations

import math

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QGridLayout, QPushButton, QSlider, QStackedWidget,
                               QVBoxLayout, QWidget)

from ..core.register import DEUTSCH_ORACLES, deutsch, grover, teleport
from ..i18n import t
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label
from .viz import AmpBars

ORACLE_KEYS = {"const0": "m6.f0", "const1": "m6.f1", "id": "m6.fid", "not": "m6.fnot"}


class AlgorithmsPage(ModulePage):
    steps = [
        Step("m6.s1", lambda s, e: e == "deutsch_done" and s["balanced"], "deutsch"),
        Step("m6.s2", lambda s, e: e == "grover_done", "grover"),
        Step("m6.s3", lambda s, e: e == "teleport_done", "teleport"),
        Step("m6.s4", None, None),
    ]

    def build(self) -> None:
        self.rng = np.random.default_rng()
        tabs = self.row(stretch_end=True)
        self.tab_btns = {}
        for key, concept in (("deutsch", "deutsch"), ("grover", "grover"), ("teleport", "teleport")):
            b = QPushButton(t("m6." + key))
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self.show_tab(k))
            self._explainable(b, concept, action=True)
            self.tab_btns[key] = b
            tabs.insertWidget(len(self.tab_btns) - 1, b)
        self.stage.addLayout(tabs)
        self.stack = QStackedWidget()
        self.stack.setObjectName("views")
        self.stack.setStyleSheet("QStackedWidget#views { background: transparent; }")
        self.stage.addWidget(self.stack, 1)
        self.views = {"deutsch": self._deutsch_view(), "grover": self._grover_view(),
                      "teleport": self._teleport_view()}
        for v in self.views.values():
            self.stack.addWidget(v)
        nav = self.row(self.button(t("ui.restart"), self.restart, "circuit"),
                       self.button(t("ui.prev"), lambda: self.go(-1), "circuit"),
                       self.button(t("ui.next"), lambda: self.go(1), "circuit", primary=True))
        self.stage.addLayout(nav)
        self.explain_lbl = label("", "task")
        self.stage.addWidget(self.explain_lbl)
        self.tab = "deutsch"
        self.idx = 0
        self.show_tab("deutsch")

    # ---- views ------------------------------------------------------------
    def _deutsch_view(self) -> QWidget:
        w = QWidget()
        w.setObjectName("view")
        w.setStyleSheet("QWidget#view { background: transparent; }")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        h = label(t("m6.oracle"), "h2")
        self._explainable(h, "oracle")
        lay.addWidget(h)
        r = self.row()
        self.oracle_btns = {}
        for key in DEUTSCH_ORACLES:
            b = QPushButton(t(ORACLE_KEYS[key]))
            b.setObjectName("seg")
            b.setCheckable(True)
            b.clicked.connect(lambda _=False, k=key: self._set_oracle(k))
            self._explainable(b, "oracle", action=True)
            self.oracle_btns[key] = b
            r.insertWidget(len(self.oracle_btns) - 1, b)
        lay.addLayout(r)
        circ = label("<pre>q0: |0⟩ ─ H ─┤     ├─ H ─ M\n            │ U_f │\nq1: |0⟩ ─X─ H ─┤     ├─────</pre>", "muted")
        self._explainable(circ, "circuit")
        lay.addWidget(circ)
        self.d_bars = AmpBars(mode="signed")
        self._explainable(self.d_bars, "interference")
        lay.addWidget(self.d_bars, 1)
        self.oracle = "id"
        return w

    def _grover_view(self) -> QWidget:
        w = QWidget()
        w.setObjectName("view")
        w.setStyleSheet("QWidget#view { background: transparent; }")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        r = self.row(label(t("m6.nq"), wrap=False), stretch_end=False)
        self.g_n = QComboBox()
        for n in (2, 3):
            self.g_n.addItem(str(n), n)
        self.g_n.currentIndexChanged.connect(self._grover_n)
        r.addWidget(self.g_n)
        r.addSpacing(16)
        r.addWidget(label(t("m6.marked"), wrap=False))
        self.g_mark = QComboBox()
        self.g_mark.currentIndexChanged.connect(lambda: self.restart() if self.tab == "grover" else None)
        self._explainable(self.g_mark, "oracle", action=True)
        r.addWidget(self.g_mark)
        r.addStretch(1)
        lay.addLayout(r)
        self.g_bars = AmpBars(mode="signed")
        self.g_bars.show_mean = True
        self._explainable(self.g_bars, "grover")
        lay.addWidget(self.g_bars, 1)
        self._grover_n()
        return w

    def _teleport_view(self) -> QWidget:
        w = QWidget()
        w.setObjectName("view")
        w.setStyleSheet("QWidget#view { background: transparent; }")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        h = label(t("m6.send"), "h2")
        self._explainable(h, "teleport")
        lay.addWidget(h)
        self.tp_theta = QSlider(Qt.Horizontal)
        self.tp_theta.setRange(0, 180)
        self.tp_theta.setValue(70)
        self.tp_phi = QSlider(Qt.Horizontal)
        self.tp_phi.setRange(0, 359)
        self.tp_phi.setValue(40)
        for s, cid in ((self.tp_theta, "theta"), (self.tp_phi, "phi")):
            s.valueChanged.connect(lambda _v: self.restart() if self.tab == "teleport" else None)
            self._explainable(s, cid, action=True)
        r = self.row(label("θ", wrap=False), stretch_end=False)
        r.addWidget(self.tp_theta, 1)
        r.addWidget(label("φ", wrap=False))
        r.addWidget(self.tp_phi, 1)
        lay.addLayout(r)
        grid = QGridLayout()
        self.tp_spheres = []
        for i, key in enumerate(("m6.alice", "m6.alice2", "m6.bob")):
            s = BlochSphere(compact=True, title=t(key))
            s.conceptClicked.connect(lambda _cid, pos: self.show_concept("reduced", pos))
            grid.addWidget(s, 0, i)
            self.tp_spheres.append(s)
        lay.addLayout(grid, 1)
        return w

    # ---- navigation ---------------------------------------------------------
    def show_tab(self, key: str) -> None:
        self.tab = key
        for k, b in self.tab_btns.items():
            b.setChecked(k == key)
        self.stack.setCurrentWidget(self.views[key])
        self.restart()

    def restart(self) -> None:
        if self.tab == "deutsch":
            self.seq = deutsch(self.oracle)
            for k, b in self.oracle_btns.items():
                b.setChecked(k == self.oracle)
        elif self.tab == "grover":
            n = self.g_n.currentData() or 2
            marked = self.g_mark.currentIndex() if self.g_mark.currentIndex() >= 0 else 0
            self.seq = grover(n, marked)
        else:
            th, ph = math.radians(self.tp_theta.value()), math.radians(self.tp_phi.value())
            self.seq = teleport(th, ph, self.rng)
        self.idx = 0
        self._show()

    def go(self, d: int) -> None:
        self.idx = max(0, min(len(self.seq) - 1, self.idx + d))
        self._show()
        if self.idx == len(self.seq) - 1:
            self.notify(f"{self.tab}_done")

    def _set_oracle(self, key: str) -> None:
        self.oracle = key
        if self.tab == "deutsch":
            self.restart()

    def _grover_n(self) -> None:
        n = self.g_n.currentData() or 2
        self.g_mark.blockSignals(True)
        self.g_mark.clear()
        for i in range(2 ** n):
            self.g_mark.addItem(f"|{format(i, f'0{n}b')}⟩", i)
        self.g_mark.setCurrentIndex(2 ** n - 1)
        self.g_mark.blockSignals(False)
        if getattr(self, "tab", None) == "grover":
            self.restart()

    def _show(self) -> None:
        item = self.seq[self.idx]
        name, reg = item[0], item[1]
        last = self.idx == len(self.seq) - 1
        if self.tab == "deutsch":
            self.d_bars.set_state(reg.labels(), reg.state)
            text = t("m6.dj." + name)
            if last:
                f0, f1 = DEUTSCH_ORACLES[self.oracle]
                text += "<br>" + t("m6.dj.bal" if f0 != f1 else "m6.dj.const")
        elif self.tab == "grover":
            n = reg.n
            marked = self.g_mark.currentIndex()
            self.g_bars.set_state(reg.labels(), reg.state, highlight=marked)
            text = t("m6.gr." + name)
            if last:
                p = reg.probabilities()[marked] * 100
                text += "<br>" + t("m6.gr.done", p=f"{p:.0f}", k=f"{(2 ** n + 1) / 2:g}")
        else:
            for q, s in enumerate(self.tp_spheres):
                s.set_vector(reg.reduced_bloch(q))
            m = item[2]
            text = t("m6.tp." + name, m0=m[0], m1=m[1]) if m else t("m6.tp." + name)
        self.explain_lbl.setText(f"<b>{self.idx + 1} / {len(self.seq)}</b> — {text}")

    # ---- page API -----------------------------------------------------------
    def snapshot(self):
        f0, f1 = DEUTSCH_ORACLES[self.oracle]
        return {"balanced": f0 != f1}

    def setup(self, name) -> None:
        if name in ("deutsch", "grover", "teleport"):
            self.show_tab(name)

    def reset(self) -> None:
        self.restart()
