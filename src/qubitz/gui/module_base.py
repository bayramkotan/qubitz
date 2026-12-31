"""Shared frame of modules 2–7: a stage on the left, the lesson and panels on the right."""
from __future__ import annotations

import math
import time

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from .. import settings
from ..i18n import t
from . import theme
from .explain import ExplainMixin
from .lesson import LessonPanel, Step, card, label


def speed() -> float:
    try:
        return max(0.25, min(4.0, float(settings.get("anim_speed", 1.0))))
    except (TypeError, ValueError):
        return 1.0


class Animator:
    """Calls ``frame(u)`` with u: 0 → 1 (eased) over ``ms``, then ``done()``."""

    def __init__(self, owner: QWidget) -> None:
        self.timer = QTimer(owner)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self._tick)
        self.job = None

    @property
    def busy(self) -> bool:
        return self.job is not None

    def run(self, ms: int, frame, done=None, ease: bool = True) -> None:
        self.ease = ease
        self.job = (frame, done, time.perf_counter(), max(1, ms / speed()) / 1000.0)
        self.timer.start()

    def _tick(self) -> None:
        frame, done, t0, dur = self.job
        u = min(1.0, (time.perf_counter() - t0) / dur)
        frame(0.5 - 0.5 * math.cos(math.pi * u) if getattr(self, "ease", True) else u)
        if u >= 1.0:
            self.timer.stop()
            self.job = None
            if done:
                done()


class ModulePage(ExplainMixin, QWidget):
    glossaryRequested = Signal(str)
    steps: list[Step] = []

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.init_explain()
        self.anim = Animator(self)
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)
        self.stage_card, self.stage = card()
        root.addWidget(self.stage_card, 4)
        holder = QWidget()
        self.right = QVBoxLayout(holder)
        self.right.setContentsMargins(0, 0, 4, 0)
        self.right.setSpacing(16)
        self.lesson = LessonPanel(self.steps)
        self.lesson.anchorClicked.connect(lambda cid: self.show_concept(cid))
        self.lesson.stepChanged.connect(lambda _i, setup: self.setup(setup))
        self.right.addWidget(self.lesson, 1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(holder)
        root.addWidget(scroll, 3)
        self.build()
        self.lesson.show_step(0)

    # ---- to override --------------------------------------------------
    def build(self) -> None: ...
    def setup(self, name) -> None: ...
    def snapshot(self): return None
    def reset(self) -> None: ...

    def refresh_level(self) -> None:
        self.lesson.refresh_level()

    def do_action(self, a) -> None:
        kind, val = a
        if kind == "gate" and hasattr(self, "apply_gate"):
            self.apply_gate(val)

    # ---- helpers ------------------------------------------------------
    def notify(self, event: str | None) -> None:
        self.lesson.notify(self.snapshot(), event)

    def panel(self, title: str, concept: str | None = None):
        frame, lay = card()
        h = label(title, "h2")
        if concept:
            self._explainable(h, concept)
        lay.addWidget(h)
        self.right.addWidget(frame)
        return lay

    def heading(self, layout, text: str, concept: str | None = None):
        h = label(text, "h2")
        if concept:
            self._explainable(h, concept)
        layout.addWidget(h)
        return h

    def button(self, text: str, slot, concept: str | None = None, gate: bool = False,
               primary: bool = False, tip: str = "") -> QPushButton:
        b = QPushButton(theme.label(text))
        if gate:
            b.setObjectName("gate")
        elif primary:
            b.setObjectName("primary")
        b.setCursor(Qt.PointingHandCursor)
        if tip:
            b.setToolTip(tip)
        b.clicked.connect(slot)
        if concept:
            self._explainable(b, concept, action=True)
        return b

    def row(self, *widgets, stretch_end: bool = True) -> QHBoxLayout:
        r = QHBoxLayout()
        r.setSpacing(8)
        for w in widgets:
            if w is None:
                r.addStretch(1)
            else:
                r.addWidget(w)
        if stretch_end:
            r.addStretch(1)
        return r

    def muted(self, text: str = "") -> object:
        return label(text, "muted")

    def text(self, key: str, **kw) -> str:
        return t(key, **kw)


__all__ = ["Animator", "ModulePage", "Step", "label", "speed"]
