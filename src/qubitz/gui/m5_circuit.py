"""Module 5 — circuit editor: place gates on a grid, run it column by column."""
from __future__ import annotations

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QGridLayout, QPushButton, QSizePolicy, QSlider, QSpinBox, QWidget

from ..core.register import Register
from ..i18n import t
from . import theme
from .bloch_widget import BlochSphere
from .lesson import Step
from .module_base import ModulePage, label
from .viz import AmpBars, CountBars

COLS = 10
SINGLE = ("H", "X", "Y", "Z", "S", "T")


class Circuit:
    """cells[(q, c)] = "H" … or ("C", target) for a CNOT control, ("T", control) for its target."""

    def __init__(self, n: int = 2) -> None:
        self.n = n
        self.cells: dict[tuple[int, int], object] = {}

    def clear(self) -> None:
        self.cells.clear()

    def remove(self, q: int, c: int) -> None:
        v = self.cells.pop((q, c), None)
        if isinstance(v, tuple):
            self.cells.pop((v[1], c), None)

    def place(self, q: int, c: int, gate: str) -> None:
        self.remove(q, c)
        self.cells[(q, c)] = gate

    def place_cnot(self, ctrl: int, tgt: int, c: int) -> None:
        self.remove(ctrl, c)
        self.remove(tgt, c)
        self.cells[(ctrl, c)] = ("C", tgt)
        self.cells[(tgt, c)] = ("T", ctrl)

    def set_n(self, n: int) -> None:
        self.n = n
        for (q, c) in list(self.cells):
            if q >= n:
                self.remove(q, c)
        for (q, c), v in list(self.cells.items()):
            if isinstance(v, tuple) and v[1] >= n:
                self.remove(q, c)

    def run(self, upto: int) -> Register:
        r = Register(self.n)
        for c in range(upto):
            for q in range(self.n):
                v = self.cells.get((q, c))
                if isinstance(v, str):
                    r.apply(v, q)
                elif isinstance(v, tuple) and v[0] == "C":
                    r.cnot(q, v[1])
        return r

    def used_columns(self) -> int:
        return max((c + 1 for (_q, c) in self.cells), default=0)


class CircuitGrid(QWidget):
    changed = Signal()
    cellClicked = Signal(int, int, object)   # q, c, button

    def __init__(self, circuit: Circuit, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.circuit = circuit
        self.pos = COLS
        self.pending: tuple[int, int] | None = None
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMouseTracking(True)

    def geometry_(self):
        left, top = 70, 18
        cw = (self.width() - left - 16) / COLS
        rh = min(64.0, (self.height() - top - 12) / max(1, self.circuit.n))
        return left, top, cw, rh

    def cell_at(self, pt) -> tuple[int, int] | None:
        left, top, cw, rh = self.geometry_()
        c = int((pt.x() - left) // cw)
        q = int((pt.y() - top) // rh)
        if 0 <= c < COLS and 0 <= q < self.circuit.n:
            return q, c
        return None

    def mouseReleaseEvent(self, e) -> None:
        cell = self.cell_at(e.position())
        if cell:
            self.cellClicked.emit(cell[0], cell[1], e.button())

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        left, top, cw, rh = self.geometry_()
        n = self.circuit.n
        # executed columns
        if self.pos > 0:
            p.setPen(Qt.NoPen)
            col = QColor(theme.CARD2)
            p.setBrush(col)
            p.drawRoundedRect(QRectF(left, top - 6, cw * self.pos, rh * n + 12), 8, 8)
        mono = QFont(self.font())
        mono.setFamilies(["JetBrains Mono", "Cascadia Code", "DejaVu Sans Mono", "monospace"])
        mono.setPointSizeF(10 * theme.SCALE)
        p.setFont(mono)
        for q in range(n):
            y = top + rh * (q + 0.5)
            p.setPen(QColor(theme.MUTED))
            p.drawText(QRectF(0, y - 10, left - 8, 20), Qt.AlignRight | Qt.AlignVCenter, f"q{q} |0⟩")
            p.setPen(QPen(QColor(theme.MUTED), 1.5))
            p.drawLine(QPointF(left, y), QPointF(left + cw * COLS, y))
        gf = QFont(self.font())
        gf.setPointSizeF(12 * theme.SCALE)
        gf.setBold(True)
        if theme.FONT_HEAD:
            gf.setFamily(theme.FONT_HEAD)
        box = min(cw, rh) * 0.66
        for (q, c), v in self.circuit.cells.items():
            cx = left + cw * (c + 0.5)
            y = top + rh * (q + 0.5)
            if isinstance(v, tuple) and v[0] == "C":
                ty = top + rh * (v[1] + 0.5)
                p.setPen(QPen(QColor(theme.TEXT), 2))
                p.drawLine(QPointF(cx, y), QPointF(cx, ty))
                p.setBrush(QColor(theme.TEXT))
                p.drawEllipse(QPointF(cx, y), 6, 6)
                p.setBrush(QColor(theme.CARD))
                rr = box * 0.36
                p.drawEllipse(QPointF(cx, ty), rr, rr)
                p.drawLine(QPointF(cx - rr, ty), QPointF(cx + rr, ty))
                p.drawLine(QPointF(cx, ty - rr), QPointF(cx, ty + rr))
            elif isinstance(v, str):
                rect = QRectF(cx - box / 2, y - box / 2, box, box)
                p.setPen(QPen(QColor(theme.TEXT), 1.6))
                p.setBrush(QColor(theme.CARD))
                p.drawRoundedRect(rect, 6, 6)
                p.setFont(gf)
                p.setPen(QColor(theme.TEXT))
                p.drawText(rect, Qt.AlignCenter, v)
        if self.pending:
            q, c = self.pending
            cx, y = left + cw * (c + 0.5), top + rh * (q + 0.5)
            p.setPen(QPen(QColor(theme.ONE), 2, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, y), 10, 10)
        # run marker
        x = left + cw * self.pos
        p.setPen(QPen(QColor(theme.ONE), 2))
        p.drawLine(QPointF(x, top - 10), QPointF(x, top + rh * n + 10))
        p.end()


class CircuitPage(ModulePage):
    steps = [
        Step("m5.s1", lambda s, e: e == "run" and s["at_end"] and s["has_h0"], "clear2"),
        Step("m5.s2", lambda s, e: e == "run" and s["at_end"] and s["n"] == 2
             and abs(s["p"].get("00", 0) - 0.5) < 1e-6 and abs(s["p"].get("11", 0) - 0.5) < 1e-6, None),
        Step("m5.s3", lambda s, e: e == "run" and s["at_end"] and s["n"] == 3
             and abs(s["p"].get("000", 0) - 0.5) < 1e-6 and abs(s["p"].get("111", 0) - 0.5) < 1e-6, None),
        Step("m5.s4", None, None),
    ]

    def build(self) -> None:
        self.circuit = Circuit(2)
        self.tool = "H"
        self.rng = np.random.default_rng()
        top = self.row(label(t("m5.qubits"), wrap=False), stretch_end=False)
        self.nq = QSpinBox()
        self.nq.setRange(1, 4)
        self.nq.setValue(2)
        self.nq.valueChanged.connect(self._set_n)
        self._explainable(self.nq, "tensor", action=True)
        top.addWidget(self.nq)
        top.addSpacing(18)
        self.tool_btns = {}
        for g in SINGLE + ("CNOT", "ERASE"):
            text = t("m5.erase") if g == "ERASE" else g
            b = QPushButton(text)
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, g=g: self.set_tool(g))
            self._explainable(b, "cnot" if g == "CNOT" else ("circuit" if g == "ERASE" else g), action=True)
            self.tool_btns[g] = b
            top.addWidget(b)
        top.addStretch(1)
        top.addWidget(self.button(t("m5.clear"), self.reset, "circuit"))
        self.stage.addLayout(top)
        self.hint = label(t("m5.hint"), "muted")
        self.stage.addWidget(self.hint)
        self.grid = CircuitGrid(self.circuit)
        self.grid.cellClicked.connect(self._cell)
        self.grid.setFixedHeight(40 + 2 * 64)
        self.stage.addWidget(self.grid)
        ctl = self.row(stretch_end=False)
        self.play_b = self.button(t("ui.play"), self.play, "circuit", primary=True)
        ctl.addWidget(self.play_b)
        self.pos_sl = QSlider(Qt.Horizontal)
        self.pos_sl.setRange(0, COLS)
        self.pos_sl.setValue(COLS)
        self.pos_sl.valueChanged.connect(self._pos)
        self._explainable(self.pos_sl, "circuit", action=True)
        ctl.addWidget(self.pos_sl, 1)
        self.col_lbl = label("", wrap=False)
        ctl.addWidget(self.col_lbl)
        self.stage.addLayout(ctl)
        self.spheres_box = QGridLayout()
        self.stage.addLayout(self.spheres_box, 1)
        self.spheres: list[BlochSphere] = []

        lay = self.panel(t("m5.amps"), "tensor")
        self.amps = AmpBars()
        self._explainable(self.amps, "tensor")
        lay.addWidget(self.amps)
        self.ket = label("", "ket")
        self._explainable(self.ket, "ket")
        lay.addWidget(self.ket)
        lay.addLayout(self.row(self.button(t("st.sample"), self.sample, "shots")))
        self.counts = CountBars()
        self.counts.empty_text = t("st.sample.empty")
        self._explainable(self.counts, "histogram")
        lay.addWidget(self.counts)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)
        self.set_tool("H")
        self._rebuild_spheres()
        self._update()

    # ---- editing ----------------------------------------------------------
    def set_tool(self, g: str) -> None:
        self.tool = g
        self.grid.pending = None
        for k, b in self.tool_btns.items():
            b.setChecked(k == g)
        self.hint.setText(t("m5.hint"))
        self.grid.update()

    def _cell(self, q: int, c: int, button) -> None:
        if self.explain_mode:
            v = self.circuit.cells.get((q, c))
            cid = v if isinstance(v, str) else ("cnot" if v else "circuit")
            self.show_concept(cid)
            return
        if button == Qt.RightButton or self.tool == "ERASE":
            self.circuit.remove(q, c)
        elif self.tool == "CNOT":
            if self.grid.pending is None or self.grid.pending[1] != c or self.grid.pending[0] == q:
                self.grid.pending = (q, c)
                self.hint.setText(t("m5.cnot_pick"))
                self.grid.update()
                return
            self.circuit.place_cnot(self.grid.pending[0], q, c)
            self.grid.pending = None
            self.hint.setText(t("m5.hint"))
        else:
            self.circuit.place(q, c, self.tool)
        self.pos_sl.setValue(COLS)
        self._update()
        self.notify("edit")

    def _set_n(self, n: int) -> None:
        self.circuit.set_n(n)
        self.grid.setFixedHeight(40 + n * 64)
        self.grid.pending = None
        self._rebuild_spheres()
        self._update()

    def _rebuild_spheres(self) -> None:
        for s in self.spheres:
            s.setParent(None)
            s.deleteLater()
        self.spheres = []
        for q in range(self.circuit.n):
            s = BlochSphere(compact=True, title=f"q{q}")
            s.setMinimumSize(120, 120)
            s.conceptClicked.connect(lambda _cid, pos: self.show_concept("reduced", pos))
            self.spheres_box.addWidget(s, 0, q)
            self.spheres.append(s)

    # ---- running ----------------------------------------------------------
    def _pos(self, v: int) -> None:
        self.grid.pos = v
        self.grid.update()
        self._update(run=True)

    def play(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
            self.play_b.setText(t("ui.play"))
            return
        self.pos_sl.setValue(0)
        self.play_b.setText(t("ui.pause"))
        from .module_base import speed
        self._timer.start(int(650 / speed()))

    def _advance(self) -> None:
        end = max(1, self.circuit.used_columns())
        if self.pos_sl.value() >= end:
            self._timer.stop()
            self.play_b.setText(t("ui.play"))
            self.pos_sl.setValue(COLS)
            return
        self.pos_sl.setValue(self.pos_sl.value() + 1)

    def _update(self, run: bool = False) -> None:
        reg = self.circuit.run(self.grid.pos)
        self.reg = reg
        self.amps.set_state(reg.labels(), reg.state)
        self.ket.setText("|ψ⟩ = " + reg.ket())
        for q, s in enumerate(self.spheres):
            s.set_vector(reg.reduced_bloch(q))
        self.col_lbl.setText(t("m5.col", i=self.grid.pos, n=COLS))
        self.counts.set_counts(None)
        self.grid.update()
        if run or self.grid.pos == COLS:
            self.notify("run")

    def sample(self) -> None:
        c = self.reg.sample(1000, self.rng)
        c = {k: v for k, v in c.items() if v or self.reg.n <= 2}
        self.counts.set_counts(c)
        self.notify("sample")

    # ---- page API -----------------------------------------------------------
    def snapshot(self):
        p = {lab: float(v) for lab, v in zip(self.reg.labels(), self.reg.probabilities())}
        return {"n": self.circuit.n, "p": p, "at_end": self.grid.pos >= max(1, self.circuit.used_columns()),
                "has_h0": any(v == "H" for (q, _c), v in self.circuit.cells.items() if q == 0)}

    def setup(self, name) -> None:
        if name == "clear2":
            self.nq.setValue(2)
            self.reset()

    def reset(self) -> None:
        self.circuit.clear()
        self.grid.pending = None
        self.pos_sl.setValue(COLS)
        self._update()

    def apply_gate(self, name: str) -> None:
        """Keyboard shortcut: put the gate into the first free column of qubit 0."""
        free = next((c for c in range(COLS) if (0, c) not in self.circuit.cells), None)
        if free is not None:
            self.circuit.place(0, free, name)
            self.pos_sl.setValue(COLS)
            self._update()
