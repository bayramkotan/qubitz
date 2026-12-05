"""First-start guided tour: dims the window and points at one area at a time."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ..i18n import t
from . import theme


class TourOverlay(QWidget):
    """``steps``: list of (callable returning the target widget or None, i18n key prefix)."""

    def __init__(self, window, steps, on_finish=None) -> None:
        super().__init__(window)
        self.window_ = window
        self.steps = steps
        self.i = 0
        self.on_finish = on_finish
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.card = QFrame(self)
        self.card.setObjectName("popup")
        self.card.setFixedWidth(400)
        lay = QVBoxLayout(self.card)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(10)
        self.count = QLabel()
        self.count.setObjectName("muted")
        self.title = QLabel()
        self.title.setObjectName("h2")
        self.title.setWordWrap(True)
        self.body = QLabel()
        self.body.setWordWrap(True)
        self.body.setTextFormat(Qt.RichText)
        lay.addWidget(self.count)
        lay.addWidget(self.title)
        lay.addWidget(self.body)
        row = QHBoxLayout()
        self.skip = QPushButton(t("tour.skip"))
        self.back = QPushButton(t("les.prev"))
        self.next = QPushButton(t("les.next"))
        self.next.setObjectName("primary")
        for b in (self.skip, self.back, self.next):
            b.setCursor(Qt.PointingHandCursor)
        self.skip.clicked.connect(self.finish)
        self.back.clicked.connect(lambda: self.go(self.i - 1))
        self.next.clicked.connect(lambda: self.go(self.i + 1))
        row.addWidget(self.skip)
        row.addStretch(1)
        row.addWidget(self.back)
        row.addWidget(self.next)
        lay.addLayout(row)
        window.installEventFilter(self)

    def start(self) -> None:
        self.setGeometry(self.window_.rect())
        self.show()
        self.raise_()
        self.go(0)

    def eventFilter(self, obj, ev) -> bool:  # noqa: N802
        if obj is self.window_ and ev.type() == QEvent.Resize:
            self.setGeometry(self.window_.rect())
            self._place()
        return False

    def go(self, i: int) -> None:
        if i >= len(self.steps):
            self.finish()
            return
        self.i = max(0, i)
        _getter, key = self.steps[self.i]
        self.count.setText(t("tour.count", i=self.i + 1, n=len(self.steps)))
        self.title.setText(t(key + ".title"))
        self.body.setText(t(key + ".body"))
        self.back.setEnabled(self.i > 0)
        self.next.setText(t("tour.done") if self.i == len(self.steps) - 1 else t("les.next"))
        self._place()
        self.update()

    def _target(self) -> QRectF | None:
        w = self.steps[self.i][0]()
        if w is None or not w.isVisible():
            return None
        tl = w.mapTo(self.window_, w.rect().topLeft())
        return QRectF(tl.x() - 6, tl.y() - 6, w.width() + 12, w.height() + 12)

    def _place(self) -> None:
        self.card.adjustSize()
        r = self._target()
        cw, ch = self.card.width(), self.card.height()
        W, H = self.width(), self.height()
        if r is None:
            x, y = (W - cw) / 2, (H - ch) / 2
        elif r.right() + 16 + cw < W:
            x, y = r.right() + 16, r.top()
        elif r.left() - 16 - cw > 0:
            x, y = r.left() - 16 - cw, r.top()
        elif r.bottom() + 16 + ch < H:
            x, y = r.left(), r.bottom() + 16
        else:
            x, y = r.left(), r.top() - 16 - ch
        x = max(12, min(W - cw - 12, x))
        y = max(12, min(H - ch - 12, y))
        self.card.move(int(x), int(y))

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRect(QRectF(self.rect()))
        r = self._target()
        if r is not None:
            hole = QPainterPath()
            hole.addRoundedRect(r, 12, 12)
            path = path.subtracted(hole)
        p.fillPath(path, QColor(0, 0, 0, 175))
        if r is not None:
            p.setPen(QColor(theme.LINK))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(r, 12, 12)
        p.end()

    def mousePressEvent(self, e) -> None:  # clicks outside the card do nothing
        e.accept()

    def finish(self) -> None:
        self.window_.removeEventFilter(self)
        self.hide()
        self.deleteLater()
        if self.on_finish:
            self.on_finish()
