"""Overview screen."""

from data.seed_data import AREAS, EDGES, S
from services.auth import USERS
from ui.base_page import Page
from ui.widgets import ListBox, Stat, card, fill, hrow, table


class Overview(Page):
    def __init__(self, app):
        super().__init__("Overview", "System status and the latest activity")
        self.cards = [Stat("Areas", "primary"), Stat("Accounts", "ok"),
                      Stat("Open reports", "warn"), Stat("Repair tickets", "bad")]
        self.lay.addLayout(hrow(*self.cards))
        tf, tl = card("System summary")
        self.t = table(["Item", "Value"])
        tl.addWidget(self.t)
        lf, ll = card("Recent activity", "Newest first")
        self.lg = ListBox()
        ll.addWidget(self.lg)
        self.lay.addLayout(hrow((tf, 1), (lf, 1), gap=18))
        self.finish()

    def refresh(self):
        vals = [len(AREAS), len(USERS), len(S["reports"]), len(S["tix"])]
        notes = ["monitored", "registered", "waiting for review", "open"]
        for c, v, n in zip(self.cards, vals, notes):
            c.val.setText(str(v))
            c.note.setText(n)
        fill(self.t, [("Areas", len(AREAS)), ("Feeder lines", len(EDGES)), ("Registered accounts", len(USERS)),
                      ("Open outage reports", len(S["reports"])), ("Open repair tickets", len(S["tix"])),
                      ("Alerts waiting in user inbox", len(S["inbox"]))], 46)
        self.lg.set([(x, "muted", None) for x in S["log"][:7]], "No activity yet.")
