"""Renders the README screenshots into docs/screenshots/ (offscreen, English UI).

Run: QT_QPA_PLATFORM=offscreen python tools/screenshots.py
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()
os.environ["APPDATA"] = os.environ["XDG_CONFIG_HOME"]
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtGui import QPainter, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from qubitz import i18n, settings  # noqa: E402
from qubitz.gui import theme  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
W, H = 1440, 900

settings.set("check_updates", False)
settings.set("tour_done", True)
settings.set("anim_speed", 4.0)
app = QApplication(sys.argv)
app.setStyle("Fusion")
theme.load_fonts()
i18n._lang = "en"

from qubitz.gui.main_window import MainWindow  # noqa: E402


def window(theme_key: str) -> MainWindow:
    theme.apply(theme_key, 1.0)
    app.setStyleSheet(theme.QSS)
    w = MainWindow()
    w.resize(W, H)
    w.show()
    QTest.qWait(250)
    return w


def save(w, name: str, popup=None) -> None:
    QTest.qWait(250)
    from qubitz.gui.anim import AmpSquare
    for a in w.findChildren(AmpSquare):   # show the finished picture, not a frame mid-play
        a.tween.finish()
    pix = w.grab()
    if popup is not None and popup.isVisible():
        p = QPainter(pix)
        p.drawPixmap(w.mapFromGlobal(popup.pos()), popup.grab())
        p.end()
    OUT.mkdir(parents=True, exist_ok=True)
    pix.save(str(OUT / f"{name}.png"), "PNG")
    print(name)


def scroll_right(page) -> None:
    area = page.lesson.parentWidget().parentWidget().parentWidget()
    area.verticalScrollBar().setValue(area.verticalScrollBar().maximum())


def wait():
    QTest.qWait(450)


def main() -> None:
    w = window("kagit")
    pg = w.pages[0]
    pg._show_step(2)
    pg.apply_gate("H"); wait()
    pg.apply_gate("S"); wait()
    pg.sample()
    save(w, "01-qubit")

    pg.show_concept("superposition", w.mapToGlobal(QPoint(760, 250)))
    save(w, "02-explain", pg.popup)
    pg.popup.close()

    w.set_module(1)
    g = w.pages[1]
    g.apply_gate("H"); wait()
    g.z_box.setChecked(True)
    save(w, "03-gates")

    w.set_module(2)
    m = w.pages[2]
    m.set_basis("X")
    m.shots_sl.setValue(6)
    m.sample()
    QTest.qWait(100)
    scroll_right(m)
    save(w, "04-measurement")

    w.set_module(3)
    e = w.pages[3]
    e.lesson.show_step(2)
    e.sample()
    QTest.qWait(100)
    scroll_right(e)
    save(w, "05-entanglement")

    w.set_module(4)
    c = w.pages[4]
    c.nq.setValue(3)
    c.circuit.place(0, 0, "H")
    c.circuit.place_cnot(0, 1, 1)
    c.circuit.place_cnot(1, 2, 2)
    c.pos_sl.setValue(10)
    c._update()
    c.sample()
    save(w, "06-circuit")

    w.set_module(5)
    a = w.pages[5]
    a.show_tab("grover")
    a.go(1); a.go(1)
    save(w, "07-algorithms")

    w.set_module(6)
    n = w.pages[6]
    n.time.setValue(90)
    save(w, "08-noise")
    w.close()

    # dark hero
    w = window("gece")
    w.set_module(3)
    e = w.pages[3]
    e.lesson.show_step(2)
    e.sample()
    QTest.qWait(100)
    scroll_right(e)
    save(w, "09-night")
    w.close()

    # themes collage: module 1 in every theme
    tiles = []
    for key in theme.THEMES:
        w = window(key)
        w.set_module(0)
        w.pages[0].apply_gate("H"); wait()
        tiles.append(w.grab().scaled(480, 300, Qt_ignore(), Qt_smooth()))
        w.close()
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    sheet = QPixmap(cols * 480 + (cols + 1) * 16, rows * 300 + (rows + 1) * 16)
    sheet.fill(Qt_transparent())
    p = QPainter(sheet)
    for i, t in enumerate(tiles):
        r, col = divmod(i, cols)
        p.drawPixmap(16 + col * 496, 16 + r * 316, t)
    p.end()
    sheet.save(str(OUT / "10-themes.png"), "PNG")
    print("10-themes")


def Qt_transparent():
    from PySide6.QtCore import Qt
    return Qt.transparent


def Qt_ignore():
    from PySide6.QtCore import Qt
    return Qt.IgnoreAspectRatio


def Qt_smooth():
    from PySide6.QtCore import Qt
    return Qt.SmoothTransformation


if __name__ == "__main__":
    main()
