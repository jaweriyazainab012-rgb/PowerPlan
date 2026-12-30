"""Fault Map screen."""

from data.seed_data import AREAS, S
from services.activity_log import L
from services.fault_flow import fault_report
from services.network import fault_areas
from ui.base_page import Page
from ui.graph_view import GraphView
from ui.widgets import ListBox, btn, card, hrow


class FaultMap(Page):
    def __init__(self, app, clickable=False, title="Fault map", sub="Red rings mark connected outage reports"):
        super().__init__(title, sub)
        self.app, self.clickable = app, clickable
        self.add_note()
        f, l = card("Network", "Three connected areas with no power raise a feeder fault")
        self.g = GraphView(self.toggle if clickable else None)
        l.addWidget(self.g)
        sf, sl = card("Reports")
        sf.setFixedWidth(360)
        self.lst = ListBox()
        sl.addWidget(self.lst)
        if clickable:
            ok, clr = btn("Confirm fault and warn users", "primary"), btn("Clear all reports", "ghost")
            ok.clicked.connect(self.confirm)
            clr.clicked.connect(self.clear)
            sl.addSpacing(6)
            sl.addWidget(ok)
            sl.addWidget(clr)
        sl.addStretch()
        self.lay.addLayout(hrow((f, 1), (sf, 0), gap=18))
        self.sticky = False
        self.finish()

    def toggle(self, k):
        S["reports"].symmetric_difference_update({k})
        self.sticky = False
        self.app.refresh()

    def confirm(self):
        bad = fault_areas()
        if not bad:
            self.sticky = True
            return self.msg("Nothing to confirm yet. A fault needs 3 connected reports.", True)
        for k in bad:
            if not any(x[0] == k for x in S["tix"]):
                S["tix"].append([k, 3])
        names = ", ".join(AREAS[k][0] for k in bad)
        fr = fault_report()
        feeds = ", ".join(AREAS[k][0] for k in fr["downstream"])
        S["inbox"].enqueue(f"Feeder fault confirmed: {names}. Cause: {fr['feeder']}, which supplies {feeds}. Crews are working on it.")
        L("Fault confirmed: " + names)
        self.sticky = True
        self.msg(f"Fault confirmed. Tickets created and users warned: {names}", kind="danger")
        self.app.refresh()

    def clear(self):
        S["reports"].clear()
        L("All reports cleared")
        self.sticky = False
        self.app.refresh()

    def refresh(self):
        bad = fault_areas()
        self.g.hn, self.g.bad, self.g.hl = set(S["reports"]), bad, set()
        if not self.sticky:
            if bad:
                fr = fault_report()
                more = [AREAS[k][0] for k in fr["downstream"] if k not in bad]
                self.msg("FEEDER FAULT SUSPECTED: " + ", ".join(AREAS[k][0] for k in bad) + f". Likely cause: {fr['feeder']}"
                         + (", which also supplies " + ", ".join(more) if more else ""), kind="danger")
            else:
                self.msg(f"{len(S['reports'])} report(s) so far. Three connected areas raise a fault."
                         + (" Click areas on the map to add or remove reports." if self.clickable else ""), kind="info")
        self.lst.set([(AREAS[k][0], "bad" if k in bad else "warn", ("Fault", "bad") if k in bad else ("Reported", "warn"))
                      for k in sorted(S["reports"], key=lambda k: AREAS[k][0])], "No reports right now.")
        self.g.update()
