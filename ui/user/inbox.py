"""Inbox screen."""

from data.seed_data import S
from ui.base_page import Page
from ui.widgets import ListBox, btn, card, pill


class Inbox(Page):
    def __init__(self, app):
        super().__init__("Inbox", "Alerts arrive in order. Read the oldest first")
        self.app = app
        self.cnt = pill("0 waiting", "info")
        b = btn("Read next alert", "primary")
        b.clicked.connect(self.read)
        self.actions.addWidget(self.cnt)
        self.actions.addWidget(b)
        self.add_note()
        f, l = card("Alerts", "First in, first out")
        self.lst = ListBox()
        l.addWidget(self.lst)
        self.lay.addWidget(f)
        self.finish()

    def read(self):
        if not S["inbox"]:
            return self.msg("Your inbox is empty.", kind="ok")
        self.msg("Read: " + S["inbox"].dequeue(), kind="info")
        self.app.refresh()

    def refresh(self):
        self.cnt.setText(f"{len(S['inbox'])} waiting")
        self.lst.set([(m, "primary", ("Oldest", "info") if i == 0 else None) for i, m in enumerate(S["inbox"])], "No new alerts.")
