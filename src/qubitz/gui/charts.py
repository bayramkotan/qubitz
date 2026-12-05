"""Probability bars and the measurement histogram."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget

from . import theme


class ProbBars(QWidget):
    """Two horizontal bars: P(0) and P(1)."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.p = (1.0, 0.0)
        self.setMinimumHeight(74)

    def set_probs(self, p0: float, p1: float) -> None:
        self.p = (p0, p1)
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        label_w, pct_w, row_h, gap = 34, 70, 26, 12
        bar_w = max(10, w - label_w - pct_w - 8)
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        for i, (val, color, name, tcolor) in enumerate(
                ((self.p[0], theme.ZERO, "0", theme.ZERO_TEXT), (self.p[1], theme.ONE, "1", theme.ONE_TEXT))):
            y = i * (row_h + gap) + 4
            p.setPen(QColor(tcolor))
            p.drawText(QRectF(0, y, label_w, row_h), Qt.AlignVCenter | Qt.AlignLeft, name)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.CARD2))
            p.drawRoundedRect(QRectF(label_w, y, bar_w, row_h), 7, 7)
            if val > 0.002:
                p.setBrush(QColor(color))
                p.drawRoundedRect(QRectF(label_w, y, max(8.0, bar_w * val), row_h), 7, 7)
            p.setPen(QColor(theme.TEXT))
            p.drawText(QRectF(label_w + bar_w + 8, y, pct_w, row_h),
                       Qt.AlignVCenter | Qt.AlignLeft, f"{val * 100:5.1f}%")
        p.end()


class Histogram(QWidget):
    """Counts of 0s and 1s after many shots."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.counts: tuple[int, int] | None = None
        self.empty_text = ""
        self.setMinimumHeight(110)

    def set_counts(self, counts: tuple[int, int] | None) -> None:
        self.counts = counts
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if not self.counts:
            p.setPen(QColor(theme.MUTED))
            p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, self.empty_text)
            p.end()
            return
        total = max(1, sum(self.counts))
        top, bottom = 22, 24
        avail = h - top - bottom
        bw = min(90.0, w * 0.22)
        for i, (n, color, name, tcolor) in enumerate(
                ((self.counts[0], theme.ZERO, "0", theme.ZERO_TEXT), (self.counts[1], theme.ONE, "1", theme.ONE_TEXT))):
            cx = w * (0.3 + 0.4 * i)
            bh = avail * n / total
            rect = QRectF(cx - bw / 2, top + avail - bh, bw, bh)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(color))
            p.drawRoundedRect(rect, 6, 6)
            p.setPen(QColor(theme.TEXT))
            p.drawText(QRectF(cx - 60, rect.top() - 20, 120, 18), Qt.AlignCenter, str(n))
            f = QFont(self.font())
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(tcolor))
            p.drawText(QRectF(cx - 30, h - bottom + 4, 60, 18), Qt.AlignCenter, name)
            p.setFont(self.font())
        p.setPen(QColor(theme.BORDER))
        p.drawLine(int(w * 0.1), int(top + avail), int(w * 0.9), int(top + avail))
        p.end()
