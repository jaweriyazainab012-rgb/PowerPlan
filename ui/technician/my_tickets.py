"""My Tickets screen."""

from data.seed_data import AREAS
from services.fault_flow import ticket_queue
from ui.base_page import Page
from ui.widgets import Stat, card, cellw, fill, hrow, sev_pill, table


class Tickets(Page):
    def __init__(self, app):
        super().__init__("My tickets", "Most severe repairs first")
        self.s1 = Stat("Open tickets", "primary")
        self.s2 = Stat("Most urgent", "bad")
        self.lay.addLayout(hrow(self.s1, self.s2))
        f, l = card("Repair queue")
        self.t = table(["Order", "Area", "Severity"])
        l.addWidget(self.t)
        self.lay.addWidget(f)
        self.finish()

    def refresh(self):
        q = ticket_queue()
        fill(self.t, [(f"#{i + 1}", AREAS[k][0], cellw(sev_pill(sv))) for i, (k, sv) in enumerate(q)])
        self.s1.val.setText(str(len(q)))
        self.s1.note.setText("waiting for repair")
        self.s2.val.setText(AREAS[q[0][0]][0] if q else "None")
        self.s2.note.setText(f"severity {q[0][1]}" if q else "all clear")
