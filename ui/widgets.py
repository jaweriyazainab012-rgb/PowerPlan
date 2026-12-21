"""Shared widgets: cards, buttons, tables, alerts."""

from PyQt5.QtWidgets import QAbstractItemView, QAbstractSpinBox, QDoubleSpinBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QPushButton, QSizePolicy, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath
from PyQt5.QtCore import QRectF, Qt
from ui.theme import C, qf


def lab(text="", name=None, wrap=False):
    q = QLabel(text)
    if name:
        q.setObjectName(name)
    q.setWordWrap(wrap)
    return q


def btn(text, kind="primary"):
    b = QPushButton(text)
    b.setObjectName(kind)
    b.setCursor(Qt.PointingHandCursor)
    return b


def pill(text, kind="neutral"):
    q = QLabel(text)
    q.setObjectName("pill")
    q.setProperty("kind", kind)
    q.setAlignment(Qt.AlignCenter)
    q.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
    q.setFixedHeight(30)
    q.setMinimumWidth(QFontMetrics(qf(11, QFont.Bold)).horizontalAdvance(text) + 42)
    return q


def cellw(w, align=Qt.AlignLeft):
    box = QWidget()
    l = QHBoxLayout(box)
    l.setContentsMargins(6, 0, 6, 0)
    if align == Qt.AlignLeft:
        l.addWidget(w)
        l.addStretch()
    else:
        l.addStretch()
        l.addWidget(w)
    return box


def card(title=None, sub=None):
    f = QFrame()
    f.setObjectName("card")
    l = QVBoxLayout(f)
    l.setContentsMargins(24, 20, 24, 22)
    l.setSpacing(14)
    f.actions = QHBoxLayout()
    f.actions.setSpacing(8)
    if title:
        top = QHBoxLayout()
        tl = QVBoxLayout()
        tl.setSpacing(2)
        tl.addWidget(lab(title, "ct"))
        if sub:
            tl.addWidget(lab(sub, "csub"))
        top.addLayout(tl)
        top.addStretch()
        top.addLayout(f.actions)
        l.addLayout(top)
    return f, l


class Stat(QFrame):
    """KPI box: coloured bar on the left, label, big monospace value, note. `key` is a colour name from C."""
    def __init__(self, title, key):
        super().__init__()
        self.setObjectName("card")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.key = key
        col = QVBoxLayout(self)
        col.setContentsMargins(28, 16, 18, 16)
        col.setSpacing(0)
        self.title, self.val, self.note = lab(title, "statt"), lab("", "statv"), lab("", "statn")
        for w in (self.title, self.val, self.note):
            col.addWidget(w)
        self.setMinimumWidth(215)

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 6, 6)
        p.setClipPath(clip)
        p.fillRect(QRectF(0, 0, 8, self.height()), QColor(C[self.key]))


class Alert(QFrame):
    """Flat message bar with a thick coloured left edge. kind: info / ok / warn / danger."""
    def __init__(self, closable=True):
        super().__init__()
        self.setObjectName("alert")
        self.hide()
        l = QHBoxLayout(self)
        l.setContentsMargins(20, 14, 12, 14)
        l.setSpacing(12)
        self.tx = QLabel()
        self.tx.setObjectName("alerttx")
        self.tx.setWordWrap(True)
        l.addWidget(self.tx, 1)
        x = QPushButton("Dismiss")
        x.setObjectName("linkbtn")
        x.setCursor(Qt.PointingHandCursor)
        x.clicked.connect(self.hide)
        x.setVisible(closable)
        l.addWidget(x)

    def text(self):
        return self.tx.text()

    def show_msg(self, text, kind="info"):
        self.setProperty("kind", kind)
        self.style().unpolish(self)
        self.style().polish(self)
        self.tx.setText(text)
        self.show()


class ListBox(QWidget):
    """Plain list rows: coloured edge, text, optional tag. Rows are (text, colour name or None, tag or None)."""
    def __init__(self):
        super().__init__()
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(0)

    def set(self, rows, empty="Nothing here yet."):
        while self.v.count():
            w = self.v.takeAt(0).widget()
            if w:
                w.setParent(None)
                w.deleteLater()
        for r in rows or [(empty, None, None)]:
            text, color, tag = r
            row = QFrame()
            row.setObjectName("row")
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 12, 0, 12)
            h.setSpacing(14)
            if color:
                bar = QFrame()
                bar.setFixedSize(5, 28)
                bar.setStyleSheet(f"background:{C[color]};border:none;")
                h.addWidget(bar, 0, Qt.AlignVCenter)
            t = lab(text, "rowt", True)
            h.addWidget(t, 1)
            if tag:
                h.addWidget(pill(*tag))
            self.v.addWidget(row)


HEAD_H = 46


def table(cols):
    t = QTableWidget(0, len(cols))
    t.setHorizontalHeaderLabels([c.upper() for c in cols])
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setShowGrid(False)
    t.setWordWrap(False)
    t.setFocusPolicy(Qt.NoFocus)
    t.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    t.horizontalHeader().setHighlightSections(False)
    t.horizontalHeader().setFixedHeight(HEAD_H)
    return t


def fill(t, rows, rh=56, empty="No data"):
    rh = max(rh, 56)
    for r in range(t.rowCount()):
        for c in range(t.columnCount()):
            old = t.cellWidget(r, c)
            if old:
                old.hide()
                t.removeCellWidget(r, c)
    t.clearContents()
    t.setRowCount(len(rows))
    for r, row in enumerate(rows):
        t.setRowHeight(r, rh)
        for c, v in enumerate(row):
            if isinstance(v, QWidget):
                t.setCellWidget(r, c, v)
            else:
                t.setItem(r, c, QTableWidgetItem(str(v)))
    t.setFixedHeight(HEAD_H + max(rh * len(rows), 64) + 4)
    t.setProperty("empty", not rows)


def hrow(*items, gap=16):
    r = QHBoxLayout()
    r.setSpacing(gap)
    for it in items:
        w, s = it if isinstance(it, tuple) else (it, 1)
        (r.addLayout if isinstance(w, QHBoxLayout) or isinstance(w, QVBoxLayout) else r.addWidget)(w, s)
    return r


def field(label, widget):
    v = QVBoxLayout()
    v.setSpacing(5)
    v.addWidget(lab(label, "hint"))
    v.addWidget(widget)
    return v


def sev_pill(n):
    return pill({3: "Critical", 2: "High", 1: "Low"}.get(n, str(n)), {3: "bad", 2: "warn", 1: "neutral"}.get(n, "neutral"))


def spin(lo, hi, val, step=.25, suffix=""):
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setSingleStep(step)
    s.setValue(val)
    s.setSuffix(suffix)
    s.setButtonSymbols(QAbstractSpinBox.NoButtons)
    return s


def btnrow(*bs):
    box = QWidget()
    l = QHBoxLayout(box)
    l.setContentsMargins(6, 0, 6, 0)
    l.setSpacing(8)
    l.addStretch()
    for b in bs:
        l.addWidget(b)
    return box
