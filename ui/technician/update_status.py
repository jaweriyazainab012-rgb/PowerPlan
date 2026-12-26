"""Update Status screen."""

from PyQt5.QtWidgets import QHBoxLayout
from PyQt5.QtCore import Qt
from data.seed_data import AREAS, S
from services.activity_log import L
from services.fault_flow import top_ticket
from ui.base_page import Page
from ui.widgets import btn, card, lab, sev_pill


class UpdateStatus(Page):
    def __init__(self, app):
        super().__init__("Update status", "Mark the most urgent ticket as repaired. Users get a message in their inbox")
        self.app = app
        f, l = card("Current top ticket")
        self.info = lab("", "h1")
        l.addWidget(self.info)
        self.sev = QHBoxLayout()
        l.addLayout(self.sev)
        b = btn("Mark top ticket repaired", "primary")
        b.clicked.connect(self.done)
        l.addWidget(b, 0, Qt.AlignLeft)
        self.lay.addWidget(f)
        self.add_note()
        self.finish()

    def done(self):
        q = top_ticket()
        if not q:
            return self.msg("No open tickets to update.", True)
        k = q[0]
        S["tix"] = [x for x in S["tix"] if x[0] != k]
        S["reports"].discard(k)
        S["inbox"].enqueue(f"Power restored in {AREAS[k][0]}. The repair is complete.")
        L(f"Ticket closed: {AREAS[k][0]} repaired")
        self.msg(f"Ticket closed for {AREAS[k][0]}. Users have been told.", kind="ok")
        self.app.refresh()

    def refresh(self):
        q = top_ticket()
        self.info.setText(AREAS[q[0]][0] if q else "No open tickets")
        while self.sev.count():
            w = self.sev.takeAt(0).widget()
            if w:
                w.deleteLater()
        if q:
            self.sev.addWidget(sev_pill(q[1]))
        self.sev.addStretch()
