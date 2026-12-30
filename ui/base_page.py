"""Common page class every screen extends."""

from PyQt5.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer, Qt
from ui.theme import C
from ui.widgets import lab


class Page(QScrollArea):
    def __init__(self, title, sub):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        inner.setObjectName("inner")
        self.setWidget(inner)
        self.lay = QVBoxLayout(inner)
        self.lay.setContentsMargins(36, 30, 36, 36)
        self.lay.setSpacing(22)
        head = QHBoxLayout()
        tl = QVBoxLayout()
        tl.setSpacing(2)
        tl.addWidget(lab(title, "h1"))
        tl.addWidget(lab(sub, "sub"))
        head.addLayout(tl)
        head.addStretch()
        self.actions = QHBoxLayout()
        self.actions.setSpacing(10)
        head.addLayout(self.actions)
        self.lay.addLayout(head)
        # pop-up message: floats over the bottom of the screen, so it is seen at any scroll position
        self.toast = lab("", None, True)
        self.toast.setParent(self)
        self.toast.setAlignment(Qt.AlignCenter)
        self.toast.hide()
        self.toast_timer = QTimer(self)
        self.toast_timer.setSingleShot(True)
        self.toast_timer.timeout.connect(self.toast.hide)

    def msg(self, text, bad=False, kind=None):
        kind = kind or ("danger" if bad else "info")
        col = C[{"danger": "bad", "ok": "ok", "warn": "warn"}.get(kind, "primary")]
        self.toast.setStyleSheet(f"background:{C['surface']};color:{C['text']};border:2px solid {col};"
                                 f"border-left:10px solid {col};border-radius:8px;padding:14px 22px;font-size:17px;font-weight:700;")
        self.toast.setText(text)
        self.place_toast()
        self.toast.show()
        self.toast.raise_()
        self.toast_timer.start(4000)

    def place_toast(self):
        w = min(520, self.width() - 40)
        self.toast.setFixedWidth(w)
        self.toast.adjustSize()
        self.toast.move((self.width() - w) // 2, self.height() - self.toast.height() - 24)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.place_toast()

    def add_note(self):
        pass          # messages now float (see msg), no space is needed in the page

    def finish(self):
        self.lay.addStretch()

    def refresh(self):
        pass
