"""Announcements screen."""

from PyQt5.QtWidgets import QLineEdit
from data.seed_data import S
from services.activity_log import L
from ui.base_page import Page
from ui.widgets import ListBox, btn, card, hrow


class Announce(Page):
    def __init__(self, app):
        super().__init__("Announcements", "Messages go to every user's inbox in the order you send them")
        self.app = app
        f, l = card("New announcement")
        self.e = QLineEdit()
        self.e.setPlaceholderText("Write an announcement")
        self.e.returnPressed.connect(self.send)
        b = btn("Send to all users", "primary")
        b.clicked.connect(self.send)
        l.addLayout(hrow((self.e, 1), (b, 0)))
        self.lay.addWidget(f)
        self.add_note()
        hf, hl = card("Sent this session")
        self.hist = ListBox()
        hl.addWidget(self.hist)
        self.lay.addWidget(hf)
        self.finish()

    def send(self):
        v = self.e.text().strip()
        if not v:
            return self.msg("Write a message first.", True)
        S["inbox"].enqueue("Announcement: " + v)
        S["sent"].insert(0, v)
        L("Announcement sent")
        self.e.clear()
        self.msg(f"Sent. {len(S['inbox'])} alert(s) now wait in the user inbox.", kind="ok")
        self.app.refresh()

    def refresh(self):
        self.hist.set([(m, "primary", None) for m in S["sent"][:6]], "Nothing sent yet.")
