"""Themes: colours, fonts and the application style sheet.

The module's upper-case names always hold the ACTIVE theme; `apply(key)`
switches them and rebuilds `QSS`. Widgets read `theme.X` when they paint or
are built, so a rebuilt window picks the new theme up. "klasik" is the
original v0.0.1 look and must stay byte-for-byte the same (see the test).
"""
from __future__ import annotations

import re
from pathlib import Path

DEFAULT = "klasik"

# name keys are i18n keys: "theme.<key>"
_CLASSIC = dict(
    BG="#0f1420", CARD="#171e2e", CARD2="#1e2740", BORDER="#2a3550", TEXT="#e6ebf5",
    MUTED="#8b97b3", ACCENT="#8b6cff", ZERO="#22d3ee", ONE="#f59e0b", OK="#34d399",
    ARROW="#ff5d8f", ZERO_TEXT="#22d3ee", ONE_TEXT="#f59e0b",
    DISABLED="#56607a", DISABLED_BORDER="#222b40", HOVER_BG="#262f4b", ON_ACCENT="white",
    PRIMARY_HOVER="#9d82ff", PRIMARY_DIS_BG="#3a3260", PRIMARY_DIS_FG="#8a83b0",
    ON_OK="#062b1f", HANDLE="white",
    KET_FONT='"Cascadia Code", "JetBrains Mono", "DejaVu Sans Mono", monospace',
    FONT_BODY=None, FONT_HEAD=None, EMOJI=True, DARK=True,
    # Bloch sphere (RGBA tuples)
    SPHERE_STOPS=[(0.0, (120, 140, 255, 70)), (0.6, (60, 75, 150, 45)), (1.0, (20, 25, 60, 70))],
    SPHERE_EDGE=(150, 170, 255, 120), EQUATOR=(170, 185, 255, 200), MERIDIAN=(170, 185, 255, 150),
    AXIS=(200, 210, 240), AXIS_ALPHA=(170, 70), GUIDE=(255, 255, 255, 90),
    TIP_DOT=(255, 255, 255, 230), BASE_DOT=(255, 255, 255, 200), TIP_GLOW=None,
    SWATCH=("#0f1420", "#8b6cff"),
    LINK="#a48cff",
)


def _rgb(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a


def _mix(a: str, b: str, t: float) -> str:
    """Blend hex colour a toward b by t (0..1)."""
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ra[:3], rb[:3]))


def _modern(*, dark: bool, head: str, body: str, bg: str, surface: str, ink: str, body2: str,
            muted: str, line: str, zero: str, one: str, zero_text: str, one_text: str,
            sphere_a: str, sphere_b: str, sphere_line: str) -> dict:
    """A theme of the new design: ink on paper (or paper on ink), no emoji."""
    return dict(
        BG=bg, CARD=surface, CARD2=bg, BORDER=line, TEXT=ink, MUTED=muted, ACCENT=ink,
        ZERO=zero, ONE=one, OK="#4fbf82" if dark else "#1e7a4a", ARROW=ink,
        ZERO_TEXT=zero_text, ONE_TEXT=one_text,
        DISABLED=_mix(muted, bg, 0.35), DISABLED_BORDER=line, HOVER_BG=line,
        ON_ACCENT=bg, PRIMARY_HOVER=body2, PRIMARY_DIS_BG=line, PRIMARY_DIS_FG=muted,
        ON_OK="#0b2016" if dark else "#ffffff", HANDLE=ink,
        KET_FONT='"JetBrains Mono", "Cascadia Code", monospace',
        FONT_BODY=body, FONT_HEAD=head, EMOJI=False, DARK=dark,
        SPHERE_STOPS=[(0.0, _rgb(sphere_a, 225)), (1.0, _rgb(sphere_b, 225))],
        SPHERE_EDGE=_rgb(sphere_line), EQUATOR=_rgb(sphere_line, 235), MERIDIAN=_rgb(sphere_line, 130),
        AXIS=_rgb(muted)[:3], AXIS_ALPHA=(200, 90), GUIDE=_rgb(muted, 150),
        TIP_DOT=_rgb(ink), BASE_DOT=_rgb(ink), TIP_GLOW=_rgb(one, 60),
        SWATCH=(bg, one),
        LINK=zero_text,
    )


THEMES: dict[str, dict] = {
    "klasik": _CLASSIC,
    "kagit": _modern(dark=False, head="Fraunces", body="Inter", bg="#F4F1EA", surface="#FFFDF8",
                     ink="#1B1A17", body2="#3B3935", muted="#6B675E", line="#E2DCCF",
                     zero="#2F5BD3", one="#D9601F", zero_text="#2449B0", one_text="#A9480F",
                     sphere_a="#FFFFFF", sphere_b="#E9E2D2", sphere_line="#A39D8E"),
    "gece": _modern(dark=True, head="Sora", body="Inter", bg="#0B1020", surface="#121831",
                    ink="#E8ECF8", body2="#C3CAE0", muted="#8E97B5", line="#232B4A",
                    zero="#7AA2FF", one="#FFA166", zero_text="#9DBBFF", one_text="#FFB485",
                    sphere_a="#26315C", sphere_b="#0E1430", sphere_line="#4A5684"),
    "kuzey": _modern(dark=False, head="Outfit", body="Plus Jakarta Sans", bg="#ECEFF4",
                     surface="#FFFFFF", ink="#2E3440", body2="#3B4252", muted="#5E6779",
                     line="#D8DEE9", zero="#5E81AC", one="#D08770", zero_text="#4C6E99",
                     one_text="#A35F45", sphere_a="#FFFFFF", sphere_b="#DCE2EC",
                     sphere_line="#8F9BB0"),
    "kehribar": _modern(dark=True, head="Space Grotesk", body="IBM Plex Sans", bg="#16130F",
                        surface="#1F1B16", ink="#F3E9D8", body2="#D8CBB5", muted="#A89A84",
                        line="#342D24", zero="#8DB4E2", one="#F2A541", zero_text="#A9C6EA",
                        one_text="#F5B862", sphere_a="#352D22", sphere_b="#17130E",
                        sphere_line="#6E604C"),
    "lab": _modern(dark=False, head="Manrope", body="Manrope", bg="#EEF3F1", surface="#FFFFFF",
                   ink="#0F2A2A", body2="#2C4545", muted="#557070", line="#D3E0DC",
                   zero="#1F6FB2", one="#C9572B", zero_text="#1A5E97", one_text="#A44522",
                   sphere_a="#FFFFFF", sphere_b="#D7E6E1", sphere_line="#86A39C"),
    "gul": _modern(dark=True, head="Fraunces", body="DM Sans", bg="#1A1220", surface="#231A2B",
                   ink="#F3E8F1", body2="#D9C6D5", muted="#A893A5", line="#3A2C44",
                   zero="#86A8FF", one="#FF9E7A", zero_text="#A7C0FF", one_text="#FFB59A",
                   sphere_a="#3D2E4A", sphere_b="#1C1424", sphere_line="#75607F"),
}

FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def build_qss(p: dict) -> str:
    qss = f"""
QWidget {{ background: {p['BG']}; color: {p['TEXT']}; font-size: 10.5pt; }}
QLabel {{ background: transparent; }}
QFrame#card {{ background: {p['CARD']}; border: 1px solid {p['BORDER']}; border-radius: 14px; }}
QLabel#h1 {{ font-size: 20pt; font-weight: 700; color: {p['TEXT']}; }}
QLabel#sub {{ color: {p['MUTED']}; font-size: 10.5pt; }}
QLabel#h2 {{ font-size: 13pt; font-weight: 700; }}
QLabel#muted {{ color: {p['MUTED']}; }}
QLabel#ket {{ font-size: 15pt; font-weight: 600; color: {p['TEXT']};
             font-family: {p['KET_FONT']}; }}
QLabel#task {{ background: {p['CARD2']}; border: 1px solid {p['BORDER']}; border-left: 4px solid {p['ACCENT']};
              border-radius: 8px; padding: 10px; }}
QLabel#done {{ color: {p['OK']}; font-weight: 700; }}
QLabel#result {{ font-weight: 600; }}
QListWidget {{ background: {p['CARD']}; border: 1px solid {p['BORDER']}; border-radius: 14px; padding: 6px;
              outline: 0; }}
QListWidget::item {{ padding: 10px 10px; border-radius: 8px; margin: 2px 0; }}
QListWidget::item:selected {{ background: {p['ACCENT']}; color: {p['ON_ACCENT']}; }}
QListWidget::item:disabled {{ color: {p['DISABLED']}; }}
QPushButton {{ background: {p['CARD2']}; border: 1px solid {p['BORDER']}; border-radius: 9px;
              padding: 8px 14px; color: {p['TEXT']}; }}
QPushButton:hover {{ border-color: {p['ACCENT']}; background: {p['HOVER_BG']}; }}
QPushButton:pressed {{ background: {p['ACCENT']}; }}
QPushButton:disabled {{ color: {p['DISABLED']}; border-color: {p['DISABLED_BORDER']}; }}
QPushButton#gate {{ font-size: 14pt; font-weight: 700; min-width: 46px; min-height: 40px;
                   padding: 4px; }}
QPushButton#primary {{ background: {p['ACCENT']}; border: none; color: {p['ON_ACCENT']}; font-weight: 600; }}
QPushButton#primary:hover {{ background: {p['PRIMARY_HOVER']}; }}
QPushButton#primary:disabled {{ background: {p['PRIMARY_DIS_BG']}; color: {p['PRIMARY_DIS_FG']}; }}
QPushButton#pulse {{ background: {p['OK']}; border: none; color: {p['ON_OK']}; font-weight: 700; }}
QSlider::groove:horizontal {{ height: 6px; background: {p['CARD2']}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {p['ACCENT']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {p['HANDLE']}; width: 16px; height: 16px; margin: -6px 0;
                             border-radius: 8px; }}
QComboBox {{ background: {p['CARD2']}; border: 1px solid {p['BORDER']}; border-radius: 8px; padding: 6px 10px; }}
QComboBox QAbstractItemView {{ background: {p['CARD']}; selection-background-color: {p['ACCENT']}; }}
QTextBrowser {{ background: transparent; border: none; }}
QScrollArea {{ border: none; }}
QToolTip {{ background: {p['CARD2']}; color: {p['TEXT']}; border: 1px solid {p['ACCENT']}; padding: 6px; }}
"""
    if p["FONT_BODY"]:  # new themes only: the classic look keeps the system font
        head, body = p["FONT_HEAD"], p["FONT_BODY"]
        qss += f"""QWidget {{ font-family: "{body}"; }}
QLabel#h1, QLabel#h2 {{ font-family: "{head}"; font-weight: 600; }}
QLabel#h1 {{ font-size: 21pt; }}
QPushButton#gate {{ font-family: "{head}"; font-weight: 600; }}
QPushButton#swatch {{ padding: 0; border-radius: 13px; min-width: 22px; min-height: 22px;
                     max-width: 22px; max-height: 22px; }}
QListWidget::item {{ padding: 11px 12px; }}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {p['BORDER']}; border-radius: 4px; min-height: 28px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""
    else:
        qss += """QPushButton#swatch { padding: 0; border-radius: 13px; min-width: 22px; min-height: 22px;
                     max-width: 22px; max-height: 22px; }
"""
    qss += f"""QMenuBar {{ background: {p['BG']}; color: {p['TEXT']}; padding: 2px 6px; }}
QMenuBar::item {{ background: transparent; padding: 6px 10px; border-radius: 6px; }}
QMenuBar::item:selected {{ background: {p['CARD2']}; }}
QMenu {{ background: {p['CARD']}; color: {p['TEXT']}; border: 1px solid {p['BORDER']}; padding: 6px; }}
QMenu::item {{ padding: 6px 28px 6px 22px; border-radius: 6px; }}
QMenu::item:selected {{ background: {p['CARD2']}; }}
QMenu::item:disabled {{ color: {p['DISABLED']}; }}
QMenu::separator {{ height: 1px; background: {p['BORDER']}; margin: 6px 8px; }}
QStatusBar {{ background: {p['BG']}; color: {p['MUTED']}; }}
QStatusBar QLabel {{ color: {p['MUTED']}; }}
QFrame#popup {{ background: {p['CARD']}; border: 1px solid {p['BORDER']}; border-radius: 14px; }}
QLabel#short {{ color: {p['MUTED']}; }}
QLabel#body {{ color: {p['TEXT']}; }}
QLabel#expert {{ background: {p['CARD2']}; border: 1px solid {p['BORDER']}; border-radius: 8px; padding: 10px; }}
QLabel#clickable:hover {{ color: {p['LINK']}; }}
QPushButton#seg {{ padding: 5px 12px; border-radius: 7px; }}
QPushButton#seg:checked {{ background: {p['ACCENT']}; color: {p['ON_ACCENT']}; border-color: {p['ACCENT']}; }}
QPushButton#chip {{ padding: 4px 10px; border-radius: 12px; }}
QPushButton#explain:checked {{ background: {p['ACCENT']}; color: {p['ON_ACCENT']}; border-color: {p['ACCENT']}; }}
QPushButton#update {{ background: {p['OK']}; color: {p['ON_OK']}; border: none; padding: 3px 10px; }}
QLineEdit {{ background: {p['CARD2']}; border: 1px solid {p['BORDER']}; border-radius: 8px; padding: 6px 10px; }}
QCheckBox {{ spacing: 8px; }}
QDialog {{ background: {p['BG']}; }}
QTabWidget::pane {{ border: 1px solid {p['BORDER']}; border-radius: 10px; }}
QTableWidget {{ background: {p['CARD']}; border: 1px solid {p['BORDER']}; gridline-color: {p['BORDER']}; }}
QHeaderView::section {{ background: {p['CARD2']}; color: {p['TEXT']}; border: none; padding: 6px; }}
"""
    return qss


def scale_qss(qss: str, factor: float) -> str:
    """Multiply every point size in a style sheet (the text-size setting)."""
    if abs(factor - 1.0) < 1e-6:
        return qss
    return re.sub(r"(\d+(?:\.\d+)?)pt", lambda m: f"{float(m.group(1)) * factor:.1f}pt", qss)


SCALE = 1.0
KEY = DEFAULT
QSS = ""


def apply(key: str, scale: float | None = None) -> str:
    """Make ``key`` the active theme; returns the key actually used.

    ``scale`` multiplies the text sizes (1.0 = as designed); None keeps the current one.
    """
    global KEY, QSS, SCALE
    if key not in THEMES:
        key = DEFAULT
    if scale is not None:
        SCALE = max(0.8, min(1.6, float(scale)))
    KEY = key
    globals().update(THEMES[key])
    QSS = scale_qss(build_qss(THEMES[key]), SCALE)
    return key


def label(text: str) -> str:
    """Drop a leading emoji/symbol in themes that use none ("🎲 Ölç" -> "Ölç")."""
    if EMOJI:  # noqa: F821 - set by apply()
        return text
    return re.sub(r"^[^\w|(]+\s*", "", text, flags=re.UNICODE)


def load_fonts() -> list[str]:
    """Register the bundled fonts with Qt (needs a QGuiApplication)."""
    from PySide6.QtGui import QFontDatabase
    families: set[str] = set()
    for f in sorted(FONTS_DIR.glob("*.ttf")):
        fid = QFontDatabase.addApplicationFont(str(f))
        if fid >= 0:
            families.update(QFontDatabase.applicationFontFamilies(fid))
    return sorted(families)


apply(DEFAULT)
