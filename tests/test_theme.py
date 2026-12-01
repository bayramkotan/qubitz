"""The classic theme is the original v0.0.1 look and must never drift."""
from qubitz.gui import theme

ORIGINAL_QSS = """
QWidget { background: #0f1420; color: #e6ebf5; font-size: 10.5pt; }
QLabel { background: transparent; }
QFrame#card { background: #171e2e; border: 1px solid #2a3550; border-radius: 14px; }
QLabel#h1 { font-size: 20pt; font-weight: 700; color: #e6ebf5; }
QLabel#sub { color: #8b97b3; font-size: 10.5pt; }
QLabel#h2 { font-size: 13pt; font-weight: 700; }
QLabel#muted { color: #8b97b3; }
QLabel#ket { font-size: 15pt; font-weight: 600; color: #e6ebf5;
             font-family: "Cascadia Code", "JetBrains Mono", "DejaVu Sans Mono", monospace; }
QLabel#task { background: #1e2740; border: 1px solid #2a3550; border-left: 4px solid #8b6cff;
              border-radius: 8px; padding: 10px; }
QLabel#done { color: #34d399; font-weight: 700; }
QLabel#result { font-weight: 600; }
QListWidget { background: #171e2e; border: 1px solid #2a3550; border-radius: 14px; padding: 6px;
              outline: 0; }
QListWidget::item { padding: 10px 10px; border-radius: 8px; margin: 2px 0; }
QListWidget::item:selected { background: #8b6cff; color: white; }
QListWidget::item:disabled { color: #56607a; }
QPushButton { background: #1e2740; border: 1px solid #2a3550; border-radius: 9px;
              padding: 8px 14px; color: #e6ebf5; }
QPushButton:hover { border-color: #8b6cff; background: #262f4b; }
QPushButton:pressed { background: #8b6cff; }
QPushButton:disabled { color: #56607a; border-color: #222b40; }
QPushButton#gate { font-size: 14pt; font-weight: 700; min-width: 46px; min-height: 40px;
                   padding: 4px; }
QPushButton#primary { background: #8b6cff; border: none; color: white; font-weight: 600; }
QPushButton#primary:hover { background: #9d82ff; }
QPushButton#primary:disabled { background: #3a3260; color: #8a83b0; }
QPushButton#pulse { background: #34d399; border: none; color: #062b1f; font-weight: 700; }
QSlider::groove:horizontal { height: 6px; background: #1e2740; border-radius: 3px; }
QSlider::sub-page:horizontal { background: #8b6cff; border-radius: 3px; }
QSlider::handle:horizontal { background: white; width: 16px; height: 16px; margin: -6px 0;
                             border-radius: 8px; }
QComboBox { background: #1e2740; border: 1px solid #2a3550; border-radius: 8px; padding: 6px 10px; }
QComboBox QAbstractItemView { background: #171e2e; selection-background-color: #8b6cff; }
QTextBrowser { background: transparent; border: none; }
QScrollArea { border: none; }
QToolTip { background: #1e2740; color: #e6ebf5; border: 1px solid #8b6cff; padding: 6px; }
"""


def test_classic_qss_unchanged():
    theme.apply("klasik")
    assert theme.QSS.startswith(ORIGINAL_QSS)
    # the only addition is the rule for the new theme-swatch buttons
    assert "font-family" not in theme.QSS[len(ORIGINAL_QSS):]


def test_classic_keeps_emoji_and_system_font():
    theme.apply("klasik")
    assert theme.label("🎲 Bir kez ölç") == "🎲 Bir kez ölç"
    assert theme.FONT_BODY is None


def test_modern_themes():
    for key in theme.THEMES:
        assert theme.apply(key) == key
        assert "QWidget" in theme.QSS
    theme.apply("kagit")
    assert theme.label("🎲 Bir kez ölç") == "Bir kez ölç"
    assert theme.label("↺ |0⟩'a dön") == "|0⟩'a dön"
    assert theme.label("📊 1000 kez ölç") == "1000 kez ölç"
    assert theme.apply("yok") == theme.DEFAULT
    theme.apply("klasik")


def test_fonts_bundled():
    fams = {p.name.split("_")[0] for p in theme.FONTS_DIR.glob("*.ttf")}
    assert {"Inter", "Fraunces", "Sora", "Outfit", "PlusJakartaSans", "SpaceGrotesk",
            "IBMPlexSans", "Manrope", "DMSans", "JetBrainsMono"} <= fams
