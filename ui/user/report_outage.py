"""Report Outage screen."""

from PyQt5.QtCore import Qt
from data.seed_data import AREAS, S
from services.activity_log import L
from services.network import fault_areas
from ui.base_page import Page
from ui.widgets import btn, card, cellw, fill, hrow, lab, pill, table


class Report(Page):
    def __init__(self, app):
        super().__init__("Report outage", "Tell us when your area has no power. Connected reports reveal feeder faults")
        self.app = app
        hf, hl = card()
        hl.setSpacing(14)
        hl.addWidget(lab("No electricity at your place?", "ct"))
        hl.addWidget(lab("Your report is added to the area counter. When three connected areas report no power, PowerPlan "
                         "flags a feeder fault and sends technicians.", "sub", True))
        b = btn("Report no power in my area", "primary")
        b.clicked.connect(self.go)
        hl.addWidget(b, 0, Qt.AlignLeft)
        self.add_note()
        hl.addStretch()
        sf, sl = card("Area status", "Live from reports")
        self.t = table(["Area", "Status", "Reports"])
        sl.addWidget(self.t)
        self.lay.addLayout(hrow((hf, 2), (sf, 3), gap=18))
        self.finish()

    def go(self):
        S["reports"].add(S["area"])
        L("Report: no power in " + AREAS[S["area"]][0])
        self.msg(f"Thank you. Report sent for {AREAS[S['area']][0]}. Reports so far: {len(S['reports'])}.", kind="ok")
        self.app.refresh()

    def refresh(self):
        bad = fault_areas()
        rows = []
        for k in sorted(AREAS, key=lambda k: AREAS[k][0]):
            st = pill("Fault", "bad") if k in bad else pill("Reported", "warn") if k in S["reports"] else pill("Normal", "ok")
            rows.append((AREAS[k][0], cellw(st), 1 if k in S["reports"] else 0))
        fill(self.t, rows, 46)
