"""Live animations that make the abstract parts of quantum mechanics visible.

CoinFlip   – a measurement drawn as the toss of a loaded coin: the ring around
             the coin shows how the amplitudes load it, the toss picks a face.
AmpSquare  – amplitude² = probability: the arrow (amplitude) grows, sweeps out
             a square whose area is the probability, and the area pours into
             a probability bar. The phase is shown and disappears on squaring.
"""
from __future__ import annotations

import cmath
import math
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen,
                           QRadialGradient)
from PySide6.QtWidgets import QSizePolicy, QWidget

from . import theme


def _speed() -> float:
    from .module_base import speed
    return speed()


def _font(w: QWidget, pt: float, bold: bool = False, mono: bool = False) -> QFont:
    f = QFont(w.font())
    if mono:
        f.setFamilies(["JetBrains Mono", "Cascadia Code", "DejaVu Sans Mono", "monospace"])
    f.setPointSizeF(pt * theme.SCALE)
    f.setBold(bold)
    return f


def _smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


class Tween:
    """Drives ``frame(u)`` with a linear u: 0 → 1 over ``ms`` (scaled by the speed setting)."""

    def __init__(self, owner: QWidget) -> None:
        self.timer = QTimer(owner)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self._tick)
        self.job = None

    @property
    def busy(self) -> bool:
        return self.job is not None

    def start(self, ms: int, frame, done=None) -> None:
        self.job = (frame, done, time.perf_counter(), max(1.0, ms / _speed()) / 1000.0)
        self.timer.start()

    def finish(self) -> None:
        if self.job:
            frame, done, *_ = self.job
            self.timer.stop()
            self.job = None
            frame(1.0)
            if done:
                done()

    def _tick(self) -> None:
        frame, done, t0, dur = self.job
        u = min(1.0, (time.perf_counter() - t0) / dur)
        frame(u)
        if u >= 1.0:
            self.timer.stop()
            self.job = None
            if done:
                done()


# --------------------------------------------------------------------------- coin
class CoinFlip(QWidget):
    """A loaded coin. ``set_odds`` loads it, ``flip`` tosses it and lands on a face."""

    TOSS_MS = 1150

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.setMinimumSize(250, 196)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.p = 1.0
        self.faces = ("0", "1")
        self.result: int | None = None
        self.angle = 0.0        # spin around the vertical axis
        self.lift = 0.0         # 0 on the table, 1 at the top of the toss
        self.glow = 0.0
        self.ready_text = ""
        self.tween = Tween(self)
        self.glow_tween = Tween(self)

    @property
    def busy(self) -> bool:
        return self.tween.busy

    def set_odds(self, p_first: float, faces=("0", "1")) -> None:
        if self.busy:
            return
        self.p = max(0.0, min(1.0, p_first))
        self.faces = tuple(faces)
        self.result = None
        self.angle = 0.0
        self.glow = 0.0
        self.update()

    def flip(self, result: int, done=None) -> None:
        """Toss: several half turns, landing so that face ``result`` is up."""
        self.result = None
        self.glow = 0.0
        total = landing_angle(result)

        def frame(u):
            e = 1 - (1 - u) ** 3                      # fast spin, slow landing
            self.angle = total * e
            self.lift = math.sin(math.pi * min(1.0, u * 1.15))
            self.update()

        def landed():
            self.angle = total
            self.lift = 0.0
            self.result = result
            self.glow_tween.start(700, self._pulse)
            if done:
                done()
        self.tween.start(self.TOSS_MS, frame, landed)

    def _pulse(self, u: float) -> None:
        self.glow = math.sin(math.pi * u)
        self.update()

    # ---- painting -------------------------------------------------------
    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        r = min(h * 0.24, w * 0.15)
        cx, base_y = w / 2, h * 0.44
        cy = base_y - self.lift * h * 0.13

        self._draw_ring(p, cx, base_y, r * 1.5)

        # shadow on the table
        sh = 1.0 - 0.55 * self.lift
        shadow = QColor(0, 0, 0, int(70 * sh))
        p.setPen(Qt.NoPen)
        p.setBrush(shadow)
        p.drawEllipse(QPointF(cx, base_y + r * 1.02), r * 0.95 * sh, r * 0.18 * sh)

        c = math.cos(self.angle)
        sx = max(0.06, abs(c))
        face = face_up(self.angle)
        col = QColor(theme.ZERO if face == 0 else theme.ONE)
        rim = col.darker(165)
        # coin edge (gives the toss thickness)
        edge = r * 0.10 * (1 - sx) + 1.5
        p.setBrush(rim)
        p.drawEllipse(QPointF(cx + edge * (1 if math.sin(self.angle) > 0 else -1), cy), r * sx, r)
        grad = QRadialGradient(QPointF(cx - r * 0.35 * sx, cy - r * 0.4), r * 1.5)
        grad.setColorAt(0.0, col.lighter(135))
        grad.setColorAt(1.0, col.darker(115))
        p.setBrush(QBrush(grad))
        p.setPen(QPen(rim, 2.0))
        p.drawEllipse(QPointF(cx, cy), r * sx, r)
        p.setPen(QPen(QColor(255, 255, 255, 110), 1.4))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(cx, cy), r * sx * 0.80, r * 0.80)

        if sx > 0.25:
            p.save()
            p.translate(cx, cy)
            p.scale(sx, 1.0)
            p.setFont(_font(self, 26 if len(self.faces[face]) < 2 else 20, bold=True))
            p.setPen(QColor("#ffffff") if theme.DARK or face == 1 else QColor(theme.TEXT))
            text = self.faces[face] if (self.busy or self.result is not None) else "?"
            p.drawText(QRectF(-r, -r, 2 * r, 2 * r), Qt.AlignCenter, text)
            p.restore()

        if self.glow > 0.01 and self.result is not None:
            g = QColor(theme.ZERO if self.result == 0 else theme.ONE)
            g.setAlpha(int(150 * self.glow))
            p.setPen(QPen(g, 6 * self.glow + 1))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r + 8 * self.glow, r + 8 * self.glow)

        if not self.busy and self.result is None and self.ready_text:
            p.setFont(_font(self, 9))
            p.setPen(QColor(theme.MUTED))
            p.drawText(QRectF(0, h - 22, w, 20), Qt.AlignCenter, self.ready_text)
        p.end()

    def _draw_ring(self, p: QPainter, cx: float, cy: float, rr: float) -> None:
        """The loading of the coin: a ring split p : 1−p with the two percentages."""
        rect = QRectF(cx - rr, cy - rr, 2 * rr, 2 * rr)
        span0 = int(round(360 * 16 * self.p))
        width = 7.0
        for start, span, color, idx in ((90 * 16, span0, theme.ZERO, 0),
                                        (90 * 16 + span0, 360 * 16 - span0, theme.ONE, 1)):
            if span == 0:
                continue
            c = QColor(color)
            if self.result is not None and self.result != idx:
                c.setAlpha(70)
            pen = QPen(c, width + (3 if self.result == idx else 0), Qt.SolidLine, Qt.FlatCap)
            p.setPen(pen)
            p.drawArc(rect, start, span)
        p.setFont(_font(self, 10, bold=True))
        for idx, (val, color) in enumerate(((self.p, theme.ZERO_TEXT), (1 - self.p, theme.ONE_TEXT))):
            p.setPen(QColor(color))
            text = f"{self.faces[idx]}  {val * 100:.0f}%"
            box = QRectF(cx - rr - 120, cy - 12, 108, 24) if idx == 0 else QRectF(cx + rr + 12, cy - 12, 108, 24)
            p.drawText(box, (Qt.AlignRight if idx == 0 else Qt.AlignLeft) | Qt.AlignVCenter, text)


# --------------------------------------------------------------------------- amplitude²
class AmpSquare(QWidget):
    """For each outcome: arrow |a| → square |a|² → probability bar."""

    PLAY_MS = 2600

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.rows: list[tuple[str, complex, str, str]] = []   # label, amplitude, colour, text colour
        self.u = 1.0
        self.sum_text = ""
        self.phase_text = ""
        self.tween = Tween(self)
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_amps(self, rows, play: bool = False) -> None:
        self.rows = [(lab, complex(a), c, tc) for lab, a, c, tc in rows]
        if play:
            self.play()
        else:
            if not self.tween.busy:
                self.u = 1.0
            self.update()

    def play(self) -> None:
        def frame(u):
            self.u = u
            self.update()
        self.u = 0.0
        self.tween.start(self.PLAY_MS, frame)

    def paintEvent(self, _e) -> None:
        if not self.rows:
            return
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        n = len(self.rows)
        foot = 26
        row_h = (h - foot) / n
        unit = min(row_h - 26, w * 0.26)        # length of an amplitude of 1
        fm = QFontMetricsF(_font(self, 13, bold=True, mono=True))
        x0 = max(fm.horizontalAdvance(r[0]) for r in self.rows) + 12
        bar_x = x0 + unit + 132
        bar_w = max(40.0, w - bar_x - 70)
        a1 = _smooth(self.u / 0.32)                       # arrow grows
        a2 = _smooth((self.u - 0.32) / 0.33)              # square sweeps out
        a3 = _smooth((self.u - 0.68) / 0.32)              # area pours into the bar
        total = 0.0
        for i, (lab, amp, color, tcolor) in enumerate(self.rows):
            sym = "αβγδ"[i % 4]
            mag, ph = abs(amp), cmath.phase(amp)
            prob = mag * mag
            total += prob
            top = i * row_h + 6
            base_y = top + row_h - 18
            col = QColor(color)
            # outcome label
            p.setFont(_font(self, 13, bold=True, mono=True))
            p.setPen(QColor(tcolor))
            p.drawText(QRectF(0, base_y - 30, x0 - 6, 30), Qt.AlignRight | Qt.AlignVCenter, lab)
            # unit square outline (an amplitude of 1 would fill it)
            p.setPen(QPen(QColor(theme.BORDER), 1.0, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(QRectF(x0, base_y - unit, unit, unit))
            side = mag * unit
            # the square: its height grows with a2, then it drains with a3
            if a2 > 0 and side > 0.5:
                fill = QColor(col)
                fill.setAlpha(int(150 * (1 - 0.65 * a3)))
                hgt = side * a2
                p.setPen(QPen(col, 1.6))
                p.setBrush(fill)
                p.drawRect(QRectF(x0, base_y - hgt, side, hgt))
                # the rotating edge that sweeps the square out
                if a2 < 1:
                    ang = math.pi / 2 * a2
                    p.setPen(QPen(col.darker(130), 2.4))
                    p.drawLine(QPointF(x0, base_y), QPointF(x0 + side * math.cos(ang), base_y - side * math.sin(ang)))
            # the amplitude arrow along the base
            length = side * a1
            if length > 1:
                pen = QPen(col.darker(120) if theme.DARK else col.darker(140), 3.2, Qt.SolidLine, Qt.RoundCap)
                p.setPen(pen)
                tip = QPointF(x0 + length, base_y)
                p.drawLine(QPointF(x0, base_y), tip)
                if length > 10:
                    path = QPainterPath(tip)
                    path.lineTo(tip.x() - 9, tip.y() - 5)
                    path.lineTo(tip.x() - 9, tip.y() + 5)
                    path.closeSubpath()
                    p.setPen(Qt.NoPen)
                    p.setBrush(pen.color())
                    p.drawPath(path)
            # numbers
            tx = x0 + unit + 12
            p.setFont(_font(self, 10, mono=True))
            p.setPen(QColor(theme.TEXT))
            if a1 > 0.6:
                p.drawText(QRectF(tx, base_y - 50, 122, 18), Qt.AlignLeft | Qt.AlignVCenter, f"|{sym}| = {mag:.3f}")
            if a2 > 0.9:
                p.setFont(_font(self, 10, bold=True, mono=True))
                p.drawText(QRectF(tx, base_y - 30, 122, 18), Qt.AlignLeft | Qt.AlignVCenter, f"|{sym}|² = {prob:.3f}")
            if abs(ph) > 0.01 and mag > 0.01 and a1 > 0.6 and self.phase_text:
                p.setFont(_font(self, 8.5))
                c2 = QColor(theme.MUTED)
                c2.setAlphaF(max(0.45, 1 - 0.55 * a2))
                p.setPen(c2)
                p.drawText(QRectF(tx, base_y - 12, w - tx - 4, 16), Qt.AlignLeft | Qt.AlignVCenter,
                           self.phase_text.format(d=round(math.degrees(ph))))
            # probability bar
            by = base_y - 30
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.CARD2))
            p.drawRoundedRect(QRectF(bar_x, by, bar_w, 24), 7, 7)
            if prob * a3 > 0.002:
                p.setBrush(col)
                p.drawRoundedRect(QRectF(bar_x, by, max(8.0, bar_w * prob * a3), 24), 7, 7)
            p.setFont(_font(self, 10, bold=True))
            p.setPen(QColor(theme.TEXT))
            if a3 > 0.05:
                p.drawText(QRectF(bar_x + bar_w + 6, by, 64, 24), Qt.AlignLeft | Qt.AlignVCenter,
                           f"{prob * a3 * 100:.0f}%")
            if 0.05 < a3 < 1:      # a stream of area flowing to the bar
                p.setPen(QPen(col, 2.0, Qt.DotLine))
                p.drawLine(QPointF(x0 + side, base_y - side / 2), QPointF(bar_x, by + 12))
        if self.sum_text and self.u >= 0.999:
            p.setFont(_font(self, 9))
            p.setPen(QColor(theme.MUTED))
            p.drawText(QRectF(0, h - foot, w, foot), Qt.AlignCenter, self.sum_text.format(s=f"{total:.3f}"))
        p.end()


def landing_angle(result: int, half_turns: int = 8) -> float:
    """Total spin of a toss: an even number of half turns leaves face 0 up, odd leaves face 1."""
    return (half_turns + (1 if result else 0)) * math.pi


def face_up(angle: float) -> int:
    return 0 if math.cos(angle) >= 0 else 1


def stepped(u: float, steps: int, move: float = 0.6) -> tuple[float, int]:
    """Map linear u to a stop-and-go progress: each step moves, then holds.

    Returns (progress 0..1, index of the current step starting at 1)."""
    steps = max(1, steps)
    seg = min(u * steps, steps - 1e-9)
    i = int(seg)
    f = seg - i
    return (i + _smooth(f / move)) / steps, i + 1


__all__ = ["AmpSquare", "CoinFlip", "Tween", "face_up", "landing_angle", "stepped"]
