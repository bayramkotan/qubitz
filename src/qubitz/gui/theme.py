"""Colours and the application style sheet."""
BG = "#0f1420"
CARD = "#171e2e"
CARD2 = "#1e2740"
BORDER = "#2a3550"
TEXT = "#e6ebf5"
MUTED = "#8b97b3"
ACCENT = "#8b6cff"
ZERO = "#22d3ee"   # colour of |0>
ONE = "#f59e0b"    # colour of |1>
OK = "#34d399"
ARROW = "#ff5d8f"

QSS = f"""
QWidget {{ background: {BG}; color: {TEXT}; font-size: 10.5pt; }}
QLabel {{ background: transparent; }}
QFrame#card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 14px; }}
QLabel#h1 {{ font-size: 20pt; font-weight: 700; color: {TEXT}; }}
QLabel#sub {{ color: {MUTED}; font-size: 10.5pt; }}
QLabel#h2 {{ font-size: 13pt; font-weight: 700; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#ket {{ font-size: 15pt; font-weight: 600; color: {TEXT};
             font-family: "Cascadia Code", "JetBrains Mono", "DejaVu Sans Mono", monospace; }}
QLabel#task {{ background: {CARD2}; border: 1px solid {BORDER}; border-left: 4px solid {ACCENT};
              border-radius: 8px; padding: 10px; }}
QLabel#done {{ color: {OK}; font-weight: 700; }}
QLabel#result {{ font-weight: 600; }}
QListWidget {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 14px; padding: 6px;
              outline: 0; }}
QListWidget::item {{ padding: 10px 10px; border-radius: 8px; margin: 2px 0; }}
QListWidget::item:selected {{ background: {ACCENT}; color: white; }}
QListWidget::item:disabled {{ color: #56607a; }}
QPushButton {{ background: {CARD2}; border: 1px solid {BORDER}; border-radius: 9px;
              padding: 8px 14px; color: {TEXT}; }}
QPushButton:hover {{ border-color: {ACCENT}; background: #262f4b; }}
QPushButton:pressed {{ background: {ACCENT}; }}
QPushButton:disabled {{ color: #56607a; border-color: #222b40; }}
QPushButton#gate {{ font-size: 14pt; font-weight: 700; min-width: 46px; min-height: 40px;
                   padding: 4px; }}
QPushButton#primary {{ background: {ACCENT}; border: none; color: white; font-weight: 600; }}
QPushButton#primary:hover {{ background: #9d82ff; }}
QPushButton#primary:disabled {{ background: #3a3260; color: #8a83b0; }}
QPushButton#pulse {{ background: {OK}; border: none; color: #062b1f; font-weight: 700; }}
QSlider::groove:horizontal {{ height: 6px; background: {CARD2}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: white; width: 16px; height: 16px; margin: -6px 0;
                             border-radius: 8px; }}
QComboBox {{ background: {CARD2}; border: 1px solid {BORDER}; border-radius: 8px; padding: 6px 10px; }}
QComboBox QAbstractItemView {{ background: {CARD}; selection-background-color: {ACCENT}; }}
QTextBrowser {{ background: transparent; border: none; }}
QScrollArea {{ border: none; }}
QToolTip {{ background: {CARD2}; color: {TEXT}; border: 1px solid {ACCENT}; padding: 6px; }}
"""
