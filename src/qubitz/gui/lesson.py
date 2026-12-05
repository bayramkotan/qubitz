"""The guided-lesson card shared by modules 2–7 (module 1 keeps its own)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QTextBrowser, QVBoxLayout, QWidget)

from ..i18n import t
from . import theme
from .explain import level
from .qubit_page import linkify


@dataclass(frozen=True)
class Step:
    key: str                                            # i18n prefix: <key>.title/.body/.task/.expert
    check: Optional[Callable[[Any, Optional[str]], bool]] = None
    setup: Optional[str] = None                         # page-specific name, handled by the page


def card() -> tuple[QFrame, QVBoxLayout]:
    f = QFrame()
    f.setObjectName("card")
    lay = QVBoxLayout(f)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(10)
    return f, lay


def label(text: str = "", name: str | None = None, wrap: bool = True) -> QLabel:
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    lb.setWordWrap(wrap)
    lb.setTextFormat(Qt.RichText)
    return lb


class LessonPanel(QWidget):
    """Step title, body (terms link to cards), expert note, task, done mark, back/next."""

    stepChanged = Signal(int, object)     # index, setup name
    anchorClicked = Signal(str)           # concept id

    def __init__(self, steps: list[Step], parent=None) -> None:
        super().__init__(parent)
        self.steps = steps
        self.setLayoutDirection(Qt.LeftToRight)   # lesson texts are Turkish/English
        self.step = 0
        self.done: set[int] = set()
        frame, lay = card()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(frame)
        top = QHBoxLayout()
        self.title = label("", "h2")
        self.count = label("", "muted", wrap=False)
        top.addWidget(self.title, 1)
        top.addWidget(self.count)
        lay.addLayout(top)
        self.body = QTextBrowser()
        self.body.setOpenLinks(False)
        self.body.anchorClicked.connect(self._anchor)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Ignored)
        self.body.setMinimumHeight(190)
        self.body.document().setDefaultStyleSheet(
            f"p {{ margin: 0 0 8px 0; line-height: 140%; }} b {{ color: {theme.TEXT}; }}"
            f"li {{ margin-bottom: 4px; }} a {{ color: {theme.LINK}; text-decoration: underline; }}")
        lay.addWidget(self.body, 1)
        self.expert = label("", "expert")
        lay.addWidget(self.expert)
        self.task = label("", "task")
        lay.addWidget(self.task)
        self.done_lbl = label(theme.label(t("les.done")), "done")
        lay.addWidget(self.done_lbl)
        nav = QHBoxLayout()
        self.prev_btn = QPushButton(t("les.prev"))
        self.next_btn = QPushButton(t("les.next"))
        for b in (self.prev_btn, self.next_btn):
            b.setCursor(Qt.PointingHandCursor)
        self.prev_btn.clicked.connect(lambda: self.show_step(self.step - 1))
        self.next_btn.clicked.connect(lambda: self.show_step(self.step + 1))
        nav.addWidget(self.prev_btn)
        nav.addStretch(1)
        nav.addWidget(self.next_btn)
        lay.addLayout(nav)

    def show_step(self, i: int, emit: bool = True) -> None:
        i = max(0, min(len(self.steps) - 1, i))
        self.step = i
        s = self.steps[i]
        self.title.setText(t(s.key + ".title"))
        self.count.setText(t("les.step", i=i + 1, n=len(self.steps)))
        self.body.setHtml(linkify(t(s.key + ".body")))
        self.expert.setText(t(s.key + ".expert"))
        self.expert.setVisible(level() == "expert")
        task = t(s.key + ".task") if s.check else ""
        self.task.setText(f"<b>{theme.label(t('les.task'))}:</b> {task}" if task else "")
        self.task.setVisible(bool(task))
        self.prev_btn.setEnabled(i > 0)
        self.next_btn.setEnabled(i < len(self.steps) - 1)
        self._mark()
        if emit:
            self.stepChanged.emit(i, s.setup)

    def notify(self, snapshot, event: str | None) -> None:
        s = self.steps[self.step]
        try:
            ok = bool(s.check and s.check(snapshot, event))
        except Exception:  # noqa: BLE001 - a lesson check must never break the page
            ok = False
        if ok:
            self.done.add(self.step)
        self._mark()

    def refresh_level(self) -> None:
        self.expert.setVisible(level() == "expert")

    def _mark(self) -> None:
        ok = self.step in self.done
        self.done_lbl.setVisible(ok)
        self.next_btn.setObjectName("pulse" if ok else "")
        self.next_btn.style().unpolish(self.next_btn)
        self.next_btn.style().polish(self.next_btn)

    def _anchor(self, url) -> None:
        s = url.toString()
        if s.startswith("concept:"):
            self.anchorClicked.emit(s.split(":", 1)[1])
