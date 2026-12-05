"""Click-to-learn: concept cards, the popup that shows them, and the glossary."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, Qt, Signal
from PySide6.QtGui import QCursor
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QScrollArea, QVBoxLayout, QWidget)

from .. import i18n, settings
from ..content import concepts
from ..i18n import language, t

LEVEL_KEY = "level"


def level() -> str:
    lv = settings.get(LEVEL_KEY, "standard")
    return lv if lv in concepts.LEVELS else "standard"


class FlowRow(QWidget):
    """A row of chips that wraps (simple: max 4 per line)."""

    def __init__(self, buttons: list[QPushButton], per_line: int = 4) -> None:
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        for i in range(0, len(buttons), per_line):
            row = QHBoxLayout()
            row.setSpacing(6)
            for b in buttons[i:i + per_line]:
                row.addWidget(b)
            row.addStretch(1)
            lay.addLayout(row)


class ConceptCard(QWidget):
    """Title, one-line definition, level switch, explanation, related chips, demo button."""

    related = Signal(str)
    action = Signal(object)
    levelChanged = Signal(str)

    def __init__(self, parent=None, show_glossary: bool = True) -> None:
        super().__init__(parent)
        self.cid: str | None = None
        self.show_glossary = show_glossary
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(10)

    def set_concept(self, cid: str) -> None:
        self.cid = cid
        while self.lay.count():
            item = self.lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
            elif item.layout() is not None:
                _clear(item.layout())
        card = concepts.card(cid, i18n.language())
        title = QLabel(card["title"])
        title.setObjectName("h2")
        title.setWordWrap(True)
        self.lay.addWidget(title)
        short = QLabel(card["short"])
        short.setObjectName("short")
        short.setWordWrap(True)
        self.lay.addWidget(short)

        seg = QHBoxLayout()
        seg.setSpacing(4)
        cur = level()
        for lv in concepts.LEVELS:
            b = QPushButton(t("level." + lv))
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setChecked(lv == cur)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(t("level.tip"))
            b.clicked.connect(lambda _=False, v=lv: self._set_level(v))
            seg.addWidget(b)
        seg.addStretch(1)
        self.lay.addLayout(seg)

        body = QLabel(card[cur])
        body.setObjectName("expert" if cur == "expert" else "body")
        body.setWordWrap(True)
        body.setTextFormat(Qt.RichText)
        body.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.lay.addWidget(body)

        if card["action"]:
            kind, val = card["action"]
            text = t("pop.apply", g=val) if kind == "gate" else t("pop.show")
            b = QPushButton(text)
            b.setObjectName("primary")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, a=card["action"]: self.action.emit(a))
            self.lay.addWidget(b)

        if card["related"]:
            lbl = QLabel(t("pop.related"))
            lbl.setObjectName("muted")
            self.lay.addWidget(lbl)
            chips = []
            for rid in card["related"]:
                if rid not in concepts.C:
                    continue
                c = QPushButton(concepts.card(rid, i18n.language())["title"].split(" — ")[0])
                c.setObjectName("chip")
                c.setCursor(Qt.PointingHandCursor)
                c.clicked.connect(lambda _=False, r=rid: self.related.emit(r))
                chips.append(c)
            self.lay.addWidget(FlowRow(chips, per_line=3))
        self.lay.addStretch(1)

    def _set_level(self, lv: str) -> None:
        settings.set(LEVEL_KEY, lv)
        if self.cid:
            self.set_concept(self.cid)
        self.levelChanged.emit(lv)


def _clear(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        if item.widget() is not None:
            item.widget().deleteLater()
        elif item.layout() is not None:
            _clear(item.layout())


class ConceptPopup(QFrame):
    """A floating card that closes when you click elsewhere."""

    action = Signal(object)
    levelChanged = Signal(str)
    openGlossary = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setObjectName("popup")
        self.setFixedWidth(440)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 16, 18, 16)
        outer.setSpacing(10)
        self.card = ConceptCard(self)
        self.card.related.connect(self._go)
        self.card.action.connect(self._act)
        self.card.levelChanged.connect(self._level)
        outer.addWidget(self.card)
        g = QPushButton(t("pop.glossary"))
        g.setObjectName("chip")
        g.setCursor(Qt.PointingHandCursor)
        g.clicked.connect(lambda: (self.close(), self.openGlossary.emit(self.card.cid or "")))
        outer.addWidget(g, 0, Qt.AlignRight)

    def show_concept(self, cid: str, pos: QPoint) -> None:
        self.card.set_concept(cid)
        self.adjustSize()
        self._place(pos)
        self.show()

    def _place(self, pos: QPoint) -> None:
        scr = QGuiApplication.screenAt(pos) or QGuiApplication.primaryScreen()
        geo = scr.availableGeometry()
        x = min(max(geo.left() + 8, pos.x() + 14), geo.right() - self.width() - 8)
        y = min(max(geo.top() + 8, pos.y() + 14), geo.bottom() - self.height() - 8)
        self.move(x, y)

    def _go(self, cid: str) -> None:
        pos = self.pos()
        self.card.set_concept(cid)
        self.adjustSize()
        self.move(pos)

    def _act(self, a) -> None:
        self.close()
        self.action.emit(a)

    def _level(self, lv: str) -> None:
        pos = self.pos()
        self.adjustSize()
        self.move(pos)
        self.levelChanged.emit(lv)


class GlossaryDialog(QDialog):
    """Every concept in one place: search, list, card."""

    action = Signal(object)
    levelChanged = Signal(str)

    def __init__(self, parent=None, start: str | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("gl.title"))
        self.resize(900, 620)
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(16)
        left = QVBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(t("gl.search"))
        self.search.textChanged.connect(self._filter)
        left.addWidget(self.search)
        self.list = QListWidget()
        self.list.setFixedWidth(280)
        for cid in concepts.ordered_ids():
            it = QListWidgetItem(concepts.card(cid, i18n.language())["title"])
            it.setData(Qt.UserRole, cid)
            self.list.addItem(it)
        self.list.currentItemChanged.connect(self._show)
        left.addWidget(self.list, 1)
        root.addLayout(left)
        frame = QFrame()
        frame.setObjectName("card")
        fl = QVBoxLayout(frame)
        fl.setContentsMargins(22, 20, 22, 20)
        self.card = ConceptCard(frame)
        self.card.related.connect(self.select)
        self.card.action.connect(self.action.emit)
        self.card.levelChanged.connect(self.levelChanged.emit)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.card)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        fl.addWidget(scroll)
        root.addWidget(frame, 1)
        self.select(start or concepts.ordered_ids()[0])

    def select(self, cid: str) -> None:
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == cid:
                self.list.item(i).setHidden(False)
                self.list.setCurrentRow(i)
                return

    def _show(self, cur, _prev=None) -> None:
        if cur is not None:
            self.card.set_concept(cur.data(Qt.UserRole))

    def _filter(self, text: str) -> None:
        q = text.strip().lower()
        for i in range(self.list.count()):
            it = self.list.item(i)
            cid = it.data(Qt.UserRole)
            card = concepts.card(cid, i18n.language())
            hay = " ".join([card["title"], card["short"], card["basic"], card["standard"]]).lower()
            it.setHidden(bool(q) and q not in hay)


class ExplainMixin:
    """Click-to-learn for a page: every registered widget opens its concept card.

    The page must define ``glossaryRequested = Signal(str)`` and ``do_action(a)``.
    """

    def init_explain(self) -> None:
        self.explain_mode = False
        self.popup: ConceptPopup | None = None

    def _explainable(self, w: QWidget, cid: str, action: bool = False) -> None:
        """Clicking ``w`` (right-click, or any click in explain mode) opens ``cid``'s card."""
        w.setProperty("concept", cid)
        w.setProperty("conceptAction", action)
        w.installEventFilter(self)
        if not action:
            w.setCursor(Qt.PointingHandCursor)
            if not w.toolTip():
                card = concepts.card(cid, language())
                w.setToolTip(f"<b>{card['title']}</b><br>{card['short']}<br><i>{t('hint.click')}</i>")

    def eventFilter(self, obj, ev) -> bool:  # noqa: N802 - Qt API
        cid = obj.property("concept") if hasattr(obj, "property") else None
        if not cid:
            return False
        et = ev.type()
        if et == QEvent.ContextMenu:
            return True
        if et in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick, QEvent.MouseButtonRelease):
            btn = ev.button()
            wants = btn == Qt.RightButton or (
                btn == Qt.LeftButton and (self.explain_mode or not obj.property("conceptAction")))
            if not wants:
                return False
            if et == QEvent.MouseButtonRelease:
                self.show_concept(cid, ev.globalPosition().toPoint())
            return True
        return False

    def show_concept(self, cid: str, pos: QPoint | None = None) -> None:
        if cid not in concepts.C:
            return
        if self.popup is None:
            self.popup = ConceptPopup(self)
            self.popup.action.connect(self.do_action)
            self.popup.levelChanged.connect(lambda _lv: self.refresh_level())
            self.popup.openGlossary.connect(self.glossaryRequested.emit)
        self.popup.show_concept(cid, pos or QCursor.pos())

    def set_explain_mode(self, on: bool) -> None:
        self.explain_mode = on
        if on:
            self.setCursor(Qt.WhatsThisCursor)
        else:
            self.unsetCursor()

    def _on_anchor(self, url) -> None:
        s = url.toString()
        if s.startswith("concept:"):
            self.show_concept(s.split(":", 1)[1], QCursor.pos())

    def refresh_level(self) -> None:  # pages override when their text depends on the level
        pass
