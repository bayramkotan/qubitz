"""Draws the qubitz app icon (src/qubitz/assets/icon.png, 512×512). Run: python tools/make_icon.py"""
import math
import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen, QRadialGradient

OUT = Path(__file__).resolve().parent.parent / "src" / "qubitz" / "assets" / "icon.png"


def draw(size: int = 512) -> QImage:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    s = size / 512
    bg = QPainterPath()
    bg.addRoundedRect(QRectF(16 * s, 16 * s, 480 * s, 480 * s), 112 * s, 112 * s)
    p.fillPath(bg, QColor("#141a2e"))
    c = QPointF(256 * s, 262 * s)
    r = 168 * s
    g = QRadialGradient(QPointF(c.x() - 60 * s, c.y() - 70 * s), r * 1.5)
    g.setColorAt(0, QColor(130, 150, 255, 90))
    g.setColorAt(1, QColor(40, 50, 110, 60))
    p.setBrush(g)
    p.setPen(QPen(QColor(200, 210, 255, 210), 7 * s))
    p.drawEllipse(c, r, r)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(200, 210, 255, 150), 5 * s))
    p.drawEllipse(c, r, r * 0.32)
    p.setPen(QPen(QColor(200, 210, 255, 90), 4 * s, Qt.DashLine))
    p.drawLine(QPointF(c.x(), c.y() - r), QPointF(c.x(), c.y() + r))
    ang = math.radians(-52)
    tip = QPointF(c.x() + math.cos(ang) * r * 0.92, c.y() + math.sin(ang) * r * 0.92)
    p.setPen(QPen(QColor("#ff8a3d"), 20 * s, Qt.SolidLine, Qt.RoundCap))
    neck = QPointF(c.x() + math.cos(ang) * r * 0.70, c.y() + math.sin(ang) * r * 0.70)
    p.drawLine(c, neck)
    ux, uy = math.cos(ang), math.sin(ang)
    head = QPainterPath(tip)
    head.lineTo(neck.x() - uy * 34 * s, neck.y() + ux * 34 * s)
    head.lineTo(neck.x() + uy * 34 * s, neck.y() - ux * 34 * s)
    head.closeSubpath()
    p.fillPath(head, QColor("#ff8a3d"))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#ffffff"))
    p.drawEllipse(c, 14 * s, 14 * s)
    p.end()
    return img


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    draw(512).save(str(OUT))
    print(OUT)
