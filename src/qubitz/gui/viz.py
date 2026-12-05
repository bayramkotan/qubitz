"""Visualisations for modules 2–7: amplitude bars, count bars, line plot, matrix × vector."""
from __future__ import annotations

import cmath
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from . import theme


def phase_color(phase: float) -> QColor:
    """Colour wheel for a complex phase: 0 → |0⟩ colour, π → |1⟩ colour, ±π/2 in between."""
    hue = (phase % (2 * math.pi)) / (2 * math.pi)
    base = QColor(theme.ZERO)
    h0 = base.hsvHueF() if base.hsvHueF() >= 0 else 0.55
    c = QColor.fromHsvF((h0 + hue) % 1.0, max(0.45, base.hsvSaturationF()), max(0.55, base.valueF()))
    return c


def _font(w: QWidget, pt: float, bold: bool = False, mono: bool = False) -> QFont:
    f = QFont(w.font())
    if mono:
        f.setFamilies(["JetBrains Mono", "Cascadia Code", "DejaVu Sans Mono", "monospace"])
    f.setPointSizeF(pt * theme.SCALE)
    f.setBold(bold)
    return f


class AmpBars(QWidget):
    """One bar per basis state.

    mode "prob":   height = probability, colour = phase (a small dial shows the phase).
    mode "signed": real amplitude drawn up or down from a zero line, with the mean line
                   (used for Deutsch and Grover, whose amplitudes stay real).
    """

    def __init__(self, parent=None, mode: str = "prob") -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.mode = mode
        self.labels: list[str] = []
        self.amps: list[complex] = []
        self.highlight: int | None = None
        self.show_mean = False
        self.setMinimumHeight(170)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def set_state(self, labels, amps, highlight: int | None = None) -> None:
        self.labels, self.amps, self.highlight = list(labels), [complex(a) for a in amps], highlight
        self.update()

    def paintEvent(self, _e) -> None:
        if not self.amps:
            return
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        n = len(self.amps)
        top, bottom = 18, 34
        avail = h - top - bottom
        slot = w / n
        bw = min(56.0, slot * 0.62)
        p.setFont(_font(self, 8.5, mono=True))
        if self.mode == "signed":
            zero_y = top + avail / 2
            p.setPen(QPen(QColor(theme.BORDER), 1))
            p.drawLine(QPointF(0, zero_y), QPointF(w, zero_y))
            peak = max(1e-9, max(abs(a.real) for a in self.amps))
            scale = (avail / 2 - 4) / max(peak, 1 / math.sqrt(n))
        for i, a in enumerate(self.amps):
            cx = slot * (i + 0.5)
            if self.mode == "prob":
                prob = abs(a) ** 2
                bh = avail * prob
                rect = QRectF(cx - bw / 2, top + avail - bh, bw, bh)
                col = phase_color(cmath.phase(a)) if prob > 1e-9 else QColor(theme.BORDER)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(theme.CARD2))
                p.drawRoundedRect(QRectF(cx - bw / 2, top, bw, avail), 5, 5)
                p.setBrush(col)
                if bh > 0.5:
                    p.drawRoundedRect(rect, 5, 5)
                p.setPen(QColor(theme.MUTED))
                p.drawText(QRectF(cx - 40, top + avail - bh - 16, 80, 14), Qt.AlignCenter,
                           f"{prob * 100:.0f}%" if prob > 0.004 else "")
            else:
                v = a.real
                bh = abs(v) * scale
                y = zero_y - bh if v >= 0 else zero_y
                col = QColor(theme.ZERO if v >= 0 else theme.ONE)
                p.setPen(Qt.NoPen)
                p.setBrush(col)
                p.drawRoundedRect(QRectF(cx - bw / 2, y, bw, max(bh, 1.0)), 4, 4)
                p.setPen(QColor(theme.MUTED))
                ty = y - 15 if v >= 0 else y + bh + 2
                p.drawText(QRectF(cx - 40, ty, 80, 13), Qt.AlignCenter, f"{v:+.2f}")
            if self.highlight == i:
                p.setPen(QPen(QColor(theme.TEXT), 2))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(QRectF(cx - bw / 2 - 4, top - 4, bw + 8, avail + 8), 7, 7)
            p.setPen(QColor(theme.TEXT))
            p.drawText(QRectF(cx - slot / 2, h - bottom + 6, slot, 16), Qt.AlignCenter,
                       f"|{self.labels[i]}⟩")
        if self.mode == "signed" and self.show_mean:
            mean = sum(a.real for a in self.amps) / n
            y = zero_y - mean * scale
            p.setPen(QPen(QColor(theme.TEXT), 1.5, Qt.DashLine))
            p.drawLine(QPointF(4, y), QPointF(w - 4, y))
        p.end()


class CountBars(QWidget):
    """Counts of measurement outcomes, any number of labels."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.counts: dict[str, int] = {}
        self.expected: dict[str, float] = {}
        self.empty_text = ""
        self.setMinimumHeight(150)

    def set_counts(self, counts: dict[str, int] | None, expected: dict[str, float] | None = None) -> None:
        self.counts = dict(counts or {})
        self.expected = dict(expected or {})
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
        total = max(1, sum(self.counts.values()))
        n = len(self.counts)
        top, bottom = 22, 26
        avail = h - top - bottom
        slot = w / n
        bw = min(70.0, slot * 0.55)
        palette = [theme.ZERO, theme.ONE]
        for i, (lab, c) in enumerate(self.counts.items()):
            cx = slot * (i + 0.5)
            bh = avail * c / total
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(palette[i % 2] if n <= 2 else phase_color(2 * math.pi * i / n)))
            p.drawRoundedRect(QRectF(cx - bw / 2, top + avail - bh, bw, bh), 5, 5)
            if lab in self.expected:
                ey = top + avail - avail * self.expected[lab]
                p.setPen(QPen(QColor(theme.TEXT), 1.5, Qt.DashLine))
                p.drawLine(QPointF(cx - bw / 2 - 6, ey), QPointF(cx + bw / 2 + 6, ey))
            p.setPen(QColor(theme.TEXT))
            p.setFont(_font(self, 9))
            p.drawText(QRectF(cx - 50, top + avail - bh - 18, 100, 16), Qt.AlignCenter, str(c))
            p.setFont(_font(self, 9, bold=True, mono=True))
            p.drawText(QRectF(cx - slot / 2, h - bottom + 4, slot, 18), Qt.AlignCenter, lab)
        p.end()


class LinePlot(QWidget):
    """Several y(x) series with a legend; y in [ymin, ymax]."""

    def __init__(self, parent=None, ymin: float = 0.0, ymax: float = 1.0) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.ymin, self.ymax = ymin, ymax
        self.series: list[tuple[str, str, list[tuple[float, float]], bool]] = []
        self.xlabel = ""
        self.marker_x: float | None = None
        self.log_x = False
        self.setMinimumHeight(170)

    def set_series(self, series, xlabel: str = "", marker_x: float | None = None) -> None:
        self.series, self.xlabel, self.marker_x = series, xlabel, marker_x
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        left, right, top, bottom = 38, 12, 24, 26
        pw, ph = w - left - right, h - top - bottom
        pts = [pt for _, _, s, _ in self.series for pt in s]
        if not pts:
            p.end()
            return
        xs = [x for x, _ in pts]
        x0, x1 = min(xs), max(xs) if max(xs) > min(xs) else min(xs) + 1

        def tx(x):
            if self.log_x:
                return left + pw * (math.log10(max(x, 1)) - math.log10(max(x0, 1))) / max(
                    1e-9, math.log10(max(x1, 1)) - math.log10(max(x0, 1)))
            return left + pw * (x - x0) / (x1 - x0)

        def ty(y):
            return top + ph * (1 - (y - self.ymin) / (self.ymax - self.ymin))

        p.setPen(QPen(QColor(theme.BORDER), 1))
        for frac in (0, 0.5, 1):
            y = self.ymin + frac * (self.ymax - self.ymin)
            p.drawLine(QPointF(left, ty(y)), QPointF(w - right, ty(y)))
            p.setPen(QColor(theme.MUTED))
            p.setFont(_font(self, 8))
            p.drawText(QRectF(0, ty(y) - 8, left - 6, 16), Qt.AlignRight | Qt.AlignVCenter, f"{y:g}")
            p.setPen(QPen(QColor(theme.BORDER), 1))
        if self.marker_x is not None:
            p.setPen(QPen(QColor(theme.MUTED), 1, Qt.DashLine))
            p.drawLine(QPointF(tx(self.marker_x), top), QPointF(tx(self.marker_x), top + ph))
        lx = left + 4
        for name, color, s, dashed in self.series:
            if len(s) < 2:
                continue
            path = QPainterPath(QPointF(tx(s[0][0]), ty(s[0][1])))
            for x, y in s[1:]:
                path.lineTo(QPointF(tx(x), ty(y)))
            p.setPen(QPen(QColor(color), 2, Qt.DashLine if dashed else Qt.SolidLine))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            p.setFont(_font(self, 8.5, bold=True))
            p.setPen(QColor(color))
            p.drawText(QPointF(lx, 14), name)
            lx += p.fontMetrics().horizontalAdvance(name) + 18
        p.setPen(QColor(theme.MUTED))
        p.setFont(_font(self, 8))
        p.drawText(QRectF(left, h - 18, pw, 16), Qt.AlignRight, self.xlabel)
        p.end()


def fmt_c(z: complex, d: int = 2) -> str:
    re_ = 0.0 if abs(z.real) < 5e-4 else z.real
    im_ = 0.0 if abs(z.imag) < 5e-4 else z.imag
    if im_ == 0:
        return f"{re_:.{d}f}"
    if re_ == 0:
        return f"{im_:.{d}f}i"
    return f"{re_:.{d}f}{'+' if im_ >= 0 else '−'}{abs(im_):.{d}f}i"


class MatrixView(QWidget):
    """U · (α, β) = (α', β'), with one row highlighted while it is being computed."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.name = ""
        self.u = None
        self.vin = (1, 0)
        self.vout = (1, 0)
        self.row: int | None = None
        self.setMinimumHeight(150)

    def set_data(self, name, u, vin, vout, row=None) -> None:
        self.name, self.u, self.vin, self.vout, self.row = name, u, vin, vout, row
        self.update()

    def _bracket(self, p, rect: QRectF) -> None:
        p.setPen(QPen(QColor(theme.TEXT), 1.6))
        x0, x1, y0, y1 = rect.left(), rect.right(), rect.top(), rect.bottom()
        p.drawPolyline([QPointF(x0 + 6, y0), QPointF(x0, y0), QPointF(x0, y1), QPointF(x0 + 6, y1)])
        p.drawPolyline([QPointF(x1 - 6, y0), QPointF(x1, y0), QPointF(x1, y1), QPointF(x1 - 6, y1)])

    def paintEvent(self, _e) -> None:
        if self.u is None:
            return
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        h = self.height()
        f = _font(self, 10.5, mono=True)
        p.setFont(f)
        fm = p.fontMetrics()
        cells = [[fmt_c(self.u[r][c]) for c in range(2)] for r in range(2)]
        cw = max(fm.horizontalAdvance(x) for row in cells for x in row) + 18
        vin = [fmt_c(x) for x in self.vin]
        vout = [fmt_c(x) for x in self.vout]
        vw = max(fm.horizontalAdvance(x) for x in vin + vout) + 18
        rh = 30
        y0 = (h - 2 * rh) / 2
        x = 8
        p.setFont(_font(self, 13, bold=True))
        p.setPen(QColor(theme.TEXT))
        p.drawText(QRectF(x, y0, 40, 2 * rh), Qt.AlignVCenter | Qt.AlignLeft, self.name)
        x += 44
        p.setFont(f)
        m_rect = QRectF(x, y0 - 4, 2 * cw + 8, 2 * rh + 8)
        if self.row is not None:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.CARD2))
            p.drawRoundedRect(QRectF(x, y0 + self.row * rh, 2 * cw + 8, rh), 6, 6)
        self._bracket(p, m_rect)
        for r in range(2):
            for c in range(2):
                p.setPen(QColor(theme.TEXT))
                p.drawText(QRectF(x + 4 + c * cw, y0 + r * rh, cw, rh), Qt.AlignCenter, cells[r][c])
        x += 2 * cw + 8 + 14
        p.drawText(QRectF(x, y0, 16, 2 * rh), Qt.AlignCenter, "·")
        x += 22
        self._bracket(p, QRectF(x, y0 - 4, vw, 2 * rh + 8))
        for r in range(2):
            p.setPen(QColor(theme.ZERO_TEXT if r == 0 else theme.ONE_TEXT))
            p.drawText(QRectF(x, y0 + r * rh, vw, rh), Qt.AlignCenter, vin[r])
        x += vw + 14
        p.setPen(QColor(theme.TEXT))
        p.drawText(QRectF(x, y0, 16, 2 * rh), Qt.AlignCenter, "=")
        x += 22
        out_rect = QRectF(x, y0 - 4, vw, 2 * rh + 8)
        if self.row is not None:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.CARD2))
            p.drawRoundedRect(QRectF(x, y0 + self.row * rh, vw, rh), 6, 6)
        self._bracket(p, out_rect)
        for r in range(2):
            if self.row is not None and r > self.row:
                continue
            p.setPen(QColor(theme.ZERO_TEXT if r == 0 else theme.ONE_TEXT))
            p.drawText(QRectF(x, y0 + r * rh, vw, rh), Qt.AlignCenter, vout[r])
        p.end()

    def formula(self, row: int) -> str:
        """The arithmetic of one output row as text."""
        if self.u is None:
            return ""
        u, v = self.u, self.vin
        return (f"{'αβ'[row]}′ = ({fmt_c(u[row][0])})·({fmt_c(v[0])}) + "
                f"({fmt_c(u[row][1])})·({fmt_c(v[1])}) = {fmt_c(self.vout[row])}")


class PathDiagram(QWidget):
    """Interference of H · (Z) · H on |0⟩ drawn as paths whose amplitudes add or cancel."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.z = False
        self.cancel_text = "0"
        self.setMinimumHeight(230)

    def set_z(self, on: bool) -> None:
        self.z = on
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        s = -1.0 if self.z else 1.0
        xs = [w * 0.08, w * 0.42, w * 0.76]
        ys = {0: h * 0.28, 1: h * 0.72}
        r = 20.0
        h_amp = 1 / math.sqrt(2)
        edges = [  # (from col, from state, to col, to state, amplitude carried)
            (0, 0, 1, 0, h_amp), (0, 0, 1, 1, h_amp),
            (1, 0, 2, 0, 0.5), (1, 0, 2, 1, 0.5),
            (1, 1, 2, 0, 0.5 * s), (1, 1, 2, 1, -0.5 * s),
        ]
        mono = _font(self, 9.5, mono=True)
        for c0, s0, c1, s1, a in edges:
            col = QColor(theme.ZERO if a > 0 else theme.ONE)
            p.setPen(QPen(col, 2.6))
            a0 = QPointF(xs[c0] + r, ys[s0])
            a1 = QPointF(xs[c1] - r, ys[s1])
            p.drawLine(a0, a1)
            mid = (a0 + a1) / 2
            p.setFont(mono)
            p.setPen(col)
            txt = f"{a:+.2f}"
            off = -14 if s1 <= s0 else 14
            if s0 != s1:
                off = -14 if s1 == 0 else 14
            p.drawText(QRectF(mid.x() - 34, mid.y() + off - 9, 68, 18), Qt.AlignCenter, txt)
        # gate labels
        p.setFont(_font(self, 12, bold=True))
        p.setPen(QColor(theme.TEXT))
        p.drawText(QRectF((xs[0] + xs[1]) / 2 - 20, 2, 40, 20), Qt.AlignCenter, "H")
        p.drawText(QRectF((xs[1] + xs[2]) / 2 - 20, 2, 40, 20), Qt.AlignCenter, "H")
        if self.z:
            p.setPen(QColor(theme.ONE))
            p.drawText(QRectF(xs[1] - 20, h - 22, 40, 20), Qt.AlignCenter, "Z")
        finals = {0: 0.5 + 0.5 * s, 1: 0.5 - 0.5 * s}
        for c, states in ((0, (0,)), (1, (0, 1)), (2, (0, 1))):
            for st in states:
                center = QPointF(xs[c], ys[st])
                p.setPen(QPen(QColor(theme.TEXT), 1.6))
                p.setBrush(QColor(theme.CARD))
                p.drawEllipse(center, r, r)
                p.setFont(_font(self, 9.5, bold=True, mono=True))
                p.setPen(QColor(theme.ZERO_TEXT if st == 0 else theme.ONE_TEXT))
                p.drawText(QRectF(center.x() - r, center.y() - r, 2 * r, 2 * r), Qt.AlignCenter, f"|{st}⟩")
                if c == 2:
                    v = finals[st]
                    p.setFont(_font(self, 11, bold=True, mono=True))
                    p.setPen(QColor(theme.TEXT if abs(v) > 1e-9 else theme.MUTED))
                    label = f"= {v:+.0f}" if abs(v) > 1e-9 else "= 0"
                    p.drawText(QRectF(center.x() + r + 4, center.y() - 10, w - center.x() - r - 4, 20),
                               Qt.AlignLeft | Qt.AlignVCenter, label)
                    if abs(v) < 1e-9:
                        p.setFont(_font(self, 8.5))
                        p.drawText(QRectF(center.x() - 60, center.y() + r + 2, 120, 16),
                                   Qt.AlignCenter, self.cancel_text)
        p.end()
