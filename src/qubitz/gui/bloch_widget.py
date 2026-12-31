"""Interactive 3D Bloch sphere drawn with QPainter (no OpenGL needed).

Drag to rotate the view, double-click to restore it. The widget only draws;
the page tells it which vector to show, which axis a gate turns around, and
the trail the arrow has left.
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (QBrush, QColor, QFont, QPainter, QPainterPath, QPen,
                           QRadialGradient)
from PySide6.QtWidgets import QSizePolicy, QWidget

from ..core import rotate_vector
from . import theme

DEFAULT_YAW = -120.0
DEFAULT_PITCH = 18.0


class BlochSphere(QWidget):
    conceptClicked = Signal(str, QPoint)

    def __init__(self, parent=None, compact: bool = False, title: str = "") -> None:
        super().__init__(parent)
        self.setLayoutDirection(Qt.LeftToRight)
        self.compact = compact
        self.title = title
        self.setMinimumSize(*((150, 150) if compact else (380, 380)))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setCursor(Qt.OpenHandCursor)
        self.vec = (0.0, 0.0, 1.0)
        self.trail: list[tuple[float, float, float]] = []
        self.axis: tuple[float, float, float] | None = None
        self.axis_label = ""
        self.sweep = None        # (start vector, axis, swept angle, caption)
        self.yaw = DEFAULT_YAW
        self.pitch = DEFAULT_PITCH
        self._drag = None
        self._press = None
        self._cx = self._cy = 0.0
        self._r = 1.0

    # ---- API ----------------------------------------------------------
    def set_vector(self, v, keep_trail: bool = False) -> None:
        self.vec = v
        if keep_trail:
            self.trail.append(v)
            self.trail = self.trail[-240:]
        self.update()

    def clear_trail(self) -> None:
        self.trail = []
        self.sweep = None
        self.update()

    def set_sweep(self, start, axis, angle: float, caption: str = "") -> None:
        """Shade the slice of the sphere a gate has turned through so far."""
        self.sweep = (start, axis, angle, caption) if axis else None
        self.update()

    def set_axis(self, axis, label: str = "") -> None:
        self.axis = axis
        self.axis_label = label
        if axis is None:
            self.sweep = None
        self.update()

    # ---- projection ---------------------------------------------------
    def _project(self, p):
        """Bloch coordinates -> (screen x, screen y, depth). depth > 0 = front."""
        x, y, z = p
        a, e = math.radians(self.yaw), math.radians(self.pitch)
        x1 = x * math.cos(a) - y * math.sin(a)
        y1 = x * math.sin(a) + y * math.cos(a)
        up = y1 * math.sin(e) + z * math.cos(e)
        depth = -y1 * math.cos(e) + z * math.sin(e)
        return self._cx + x1 * self._r, self._cy - up * self._r, depth

    def _pt(self, p) -> QPointF:
        sx, sy, _ = self._project(p)
        return QPointF(sx, sy)

    # ---- painting -----------------------------------------------------
    def paintEvent(self, _event) -> None:
        w, h = self.width(), self.height()
        self._cx, self._cy = w / 2, h / 2
        self._r = min(w, h * 0.82) * (0.40 if self.compact else 0.36)
        if self.compact:
            self._cy = h * 0.44
        p = QPainter(self)
        p.setLayoutDirection(Qt.LeftToRight)
        p.setRenderHint(QPainter.Antialiasing)

        self._draw_circles(p, front=False)
        self._draw_axes(p, front=False)

        grad = QRadialGradient(QPointF(self._cx - self._r * 0.35, self._cy - self._r * 0.4),
                               self._r * 1.4)
        for pos, rgba in theme.SPHERE_STOPS:
            grad.setColorAt(pos, QColor(*rgba))
        p.setPen(QPen(QColor(*theme.SPHERE_EDGE), 1.6))
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(self._cx, self._cy), self._r, self._r)

        self._draw_circles(p, front=True)
        self._draw_axes(p, front=True)
        self._draw_rotation_axis(p)
        self._draw_sweep(p)
        self._draw_trail(p)
        self._draw_guides(p)
        self._draw_arrow(p)
        self._draw_labels(p)
        p.end()

    def _curve(self, fn, n=144):
        return [fn(2 * math.pi * i / n) for i in range(n + 1)]

    def _draw_polyline(self, p, pts, front: bool, color: QColor, width: float) -> None:
        pen = QPen(color, width)
        if not front:
            pen.setStyle(Qt.DashLine)
            c = QColor(color)
            c.setAlpha(int(color.alpha() * 0.45))
            pen.setColor(c)
        p.setPen(pen)
        prev = None
        for q in pts:
            sx, sy, d = self._project(q)
            if prev is not None and (d >= 0) == front and (prev[2] >= 0) == front:
                p.drawLine(QPointF(prev[0], prev[1]), QPointF(sx, sy))
            prev = (sx, sy, d)

    def _draw_circles(self, p, front: bool) -> None:
        col = QColor(*theme.MERIDIAN)
        self._draw_polyline(p, self._curve(lambda t: (math.cos(t), math.sin(t), 0)), front,
                            QColor(*theme.EQUATOR), 1.4)
        self._draw_polyline(p, self._curve(lambda t: (math.cos(t), 0, math.sin(t))), front, col, 1.0)
        self._draw_polyline(p, self._curve(lambda t: (0, math.cos(t), math.sin(t))), front, col, 1.0)

    def _draw_axes(self, p, front: bool) -> None:
        for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            for sgn in (1, -1):
                end = tuple(sgn * 1.18 * c for c in axis)
                _, _, d = self._project(end)
                if (d >= 0) != front:
                    continue
                pen = QPen(QColor(*theme.AXIS, theme.AXIS_ALPHA[0] if front else theme.AXIS_ALPHA[1]), 1.2)
                if not front:
                    pen.setStyle(Qt.DashLine)
                p.setPen(pen)
                p.drawLine(self._pt((0, 0, 0)), self._pt(end))

    def _draw_rotation_axis(self, p) -> None:
        if not self.axis:
            return
        a = self.axis
        n = math.sqrt(sum(c * c for c in a)) or 1
        a = tuple(c / n for c in a)
        pen = QPen(QColor(theme.ACCENT), 2.4, Qt.DashDotLine)
        p.setPen(pen)
        p.drawLine(self._pt(tuple(-1.3 * c for c in a)), self._pt(tuple(1.3 * c for c in a)))
        tip = self._pt(tuple(1.22 * c for c in a))
        f = QFont(self.font())
        f.setBold(True)
        f.setPointSizeF(11 * theme.SCALE)
        p.setFont(f)
        p.setPen(QColor(theme.ACCENT))
        p.drawText(tip + QPointF(10, 4), self.axis_label)

    def _draw_sweep(self, p) -> None:
        """A translucent fan from the rotation axis to the arc the tip has drawn, plus the angle."""
        if not self.sweep:
            return
        start, axis, angle, caption = self.sweep
        n = math.sqrt(sum(c * c for c in axis)) or 1
        a = tuple(c / n for c in axis)
        d = sum(s * c for s, c in zip(start, a))
        perp = math.sqrt(max(0.0, 1 - d * d))
        if perp < 0.05 or abs(angle) < 1e-3:
            return
        centre = tuple(d * c for c in a)
        steps = max(2, int(abs(angle) / math.radians(4)))
        arc = [rotate_vector(start, a, angle * k / steps) for k in range(steps + 1)]
        path = QPainterPath(self._pt(centre))
        for v in arc:
            path.lineTo(self._pt(v))
        path.closeSubpath()
        fill = QColor(theme.ACCENT)
        fill.setAlpha(55)
        edge = QColor(theme.ACCENT)
        edge.setAlpha(150)
        p.setPen(QPen(edge, 1.2))
        p.setBrush(fill)
        p.drawPath(path)
        p.drawLine(self._pt(centre), self._pt(start))
        mid = rotate_vector(start, a, angle / 2)
        lab = self._pt(tuple(c + (m - c) * 0.55 for c, m in zip(centre, mid)))
        f = QFont(self.font())
        f.setBold(True)
        f.setPointSizeF(10.5 * theme.SCALE)
        p.setFont(f)
        text = f"{abs(math.degrees(angle)):.0f}°" + (f"  {caption}" if caption else "")
        fm = p.fontMetrics()
        box = QRectF(lab.x() - fm.horizontalAdvance(text) / 2 - 6, lab.y() - 11,
                     fm.horizontalAdvance(text) + 12, 22)
        bg = QColor(theme.CARD)
        bg.setAlpha(215)
        p.setPen(Qt.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(box, 6, 6)
        p.setPen(QColor(theme.TEXT))
        p.drawText(box, Qt.AlignCenter, text)

    def _draw_trail(self, p) -> None:
        n = len(self.trail)
        for i in range(1, n):
            alpha = int(40 + 180 * i / n)
            trail = QColor(theme.ARROW)
            trail.setAlpha(alpha)
            p.setPen(QPen(trail, 2.0))
            p.drawLine(self._pt(self.trail[i - 1]), self._pt(self.trail[i]))

    def _draw_guides(self, p) -> None:
        """Dashed helpers: tip -> equator plane, origin -> that foot (shows θ and φ)."""
        x, y, z = self.vec
        if abs(z) > 0.995:
            return
        foot = (x, y, 0.0)
        pen = QPen(QColor(*theme.GUIDE), 1.0, Qt.DotLine)
        p.setPen(pen)
        p.drawLine(self._pt(self.vec), self._pt(foot))
        p.drawLine(self._pt((0, 0, 0)), self._pt(foot))

    def _draw_arrow(self, p) -> None:
        tip = self._pt(self.vec)
        base = self._pt((0, 0, 0))
        if theme.TIP_GLOW:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(*theme.TIP_GLOW))
            p.drawEllipse(tip, 11.0, 11.0)
        _, _, d = self._project(self.vec)
        col = QColor(theme.ARROW)
        if d < 0:
            col.setAlpha(170)
        p.setPen(QPen(col, 4.0, Qt.SolidLine, Qt.RoundCap))
        dx, dy = tip.x() - base.x(), tip.y() - base.y()
        length = math.hypot(dx, dy)
        if length > 18:
            ux, uy = dx / length, dy / length
            head = 16.0
            neck = QPointF(tip.x() - ux * head, tip.y() - uy * head)
            p.drawLine(base, neck)
            path = QPainterPath(tip)
            path.lineTo(neck.x() - uy * 8, neck.y() + ux * 8)
            path.lineTo(neck.x() + uy * 8, neck.y() - ux * 8)
            path.closeSubpath()
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawPath(path)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(*theme.TIP_DOT))
        p.drawEllipse(tip, 4.5, 4.5)
        p.setBrush(QColor(*theme.BASE_DOT))
        p.drawEllipse(base, 3.0, 3.0)

    def _draw_labels(self, p) -> None:
        if self.compact:
            self._draw_compact_labels(p)
            return
        f = QFont(theme.FONT_HEAD) if theme.FONT_HEAD else QFont(self.font())
        if theme.FONT_HEAD:
            f.setFamilies(["JetBrains Mono", theme.FONT_HEAD])
        f.setPointSizeF(12 * theme.SCALE)
        f.setBold(True)
        p.setFont(f)
        labels = [((0, 0, 1.32), "|0⟩", theme.ZERO_TEXT), ((0, 0, -1.32), "|1⟩", theme.ONE_TEXT),
                  ((1.32, 0, 0), "|+⟩", theme.TEXT), ((-1.32, 0, 0), "|−⟩", theme.TEXT),
                  ((0, 1.32, 0), "|+i⟩", theme.TEXT), ((0, -1.32, 0), "|−i⟩", theme.TEXT)]
        for pos, text, color in labels:
            sx, sy, d = self._project(pos)
            c = QColor(color)
            c.setAlpha(255 if d >= -0.2 else 120)
            p.setPen(c)
            p.drawText(QPointF(sx - 14, sy + 6), text)
        f.setPointSizeF(9 * theme.SCALE)
        f.setBold(False)
        p.setFont(f)
        p.setPen(QColor(theme.MUTED))
        for pos, text in (((1.12, 0, 0), "x"), ((0, 1.12, 0), "y"), ((0, 0, 1.12), "z")):
            sx, sy, _ = self._project(pos)
            p.drawText(QPointF(sx + 6, sy - 4), text)

    def _draw_compact_labels(self, p) -> None:
        f = QFont(self.font())
        f.setFamilies(["JetBrains Mono", "Cascadia Code", "DejaVu Sans Mono", "monospace"])
        f.setPointSizeF(9 * theme.SCALE)
        f.setBold(True)
        p.setFont(f)
        for pos, text, color in (((0, 0, 1.3), "|0⟩", theme.ZERO_TEXT), ((0, 0, -1.3), "|1⟩", theme.ONE_TEXT)):
            sx, sy, _ = self._project(pos)
            p.setPen(QColor(color))
            p.drawText(QPointF(sx - 10, sy + 4), text)
        x, y, z = self.vec
        r = (x * x + y * y + z * z) ** 0.5
        f.setBold(False)
        f.setPointSizeF(8.5 * theme.SCALE)
        p.setFont(f)
        p.setPen(QColor(theme.MUTED))
        text = (f"{self.title} · " if self.title else "") + f"|r| = {r:.2f}"
        p.drawText(QRectF(0, self._cy + self._r * 1.42, self.width(), 18), Qt.AlignCenter, text)

    # ---- interaction --------------------------------------------------
    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.LeftButton:
            self._drag = e.position()
            self._press = e.position()
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, e) -> None:
        if self._drag is None:
            return
        d = e.position() - self._drag
        self._drag = e.position()
        self.yaw -= d.x() * 0.5
        self.pitch = max(-85.0, min(85.0, self.pitch + d.y() * 0.5))
        self.update()

    def mouseReleaseEvent(self, e) -> None:
        self._drag = None
        self.setCursor(Qt.OpenHandCursor)
        start, self._press = self._press, None
        if e.button() == Qt.RightButton or (
                start is not None and (e.position() - start).manhattanLength() < 5):
            cid = self.hit_test(e.position())
            if cid:
                self.conceptClicked.emit(cid, e.globalPosition().toPoint())

    def hit_test(self, pos) -> str | None:
        """Which concept is under ``pos``: a labelled state, the arrow, an axis, the sphere."""
        def near(p3, r):
            sx, sy, _ = self._project(p3)
            return (sx - pos.x()) ** 2 + (sy - pos.y()) ** 2 <= r * r
        for p3, cid in (((0, 0, 1.32), "ket0"), ((0, 0, -1.32), "ket1"), ((1.32, 0, 0), "ketplus"),
                        ((-1.32, 0, 0), "ketminus"), ((0, 1.32, 0), "ketplusi"), ((0, -1.32, 0), "ketminusi")):
            if near(p3, 26):
                return cid
        if near(self.vec, 22):
            return "arrow"
        for p3 in ((1.12, 0, 0), (0, 1.12, 0), (0, 0, 1.12)):
            if near(p3, 14):
                return "axes"
        dx, dy = pos.x() - self._cx, pos.y() - self._cy
        if dx * dx + dy * dy <= self._r * self._r:
            return "bloch"
        return None

    def mouseDoubleClickEvent(self, _e) -> None:
        self.yaw, self.pitch = DEFAULT_YAW, DEFAULT_PITCH
        self.update()
