"""Common page class every screen extends."""

from PyQt5.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget
from ui.widgets import Alert, lab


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
        self.note = Alert()

    def msg(self, text, bad=False, kind=None):
        self.note.show_msg(text, kind or ("danger" if bad else "info"))

    def add_note(self):
        self.lay.addWidget(self.note)

    def finish(self):
        self.lay.addStretch()

    def refresh(self):
        pass
