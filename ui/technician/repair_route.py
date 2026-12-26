"""Repair Route screen."""

from data.seed_data import AREAS
from services.fault_flow import top_ticket
from services.network import route
from ui.base_page import Page
from ui.graph_view import GraphView
from ui.widgets import ListBox, card, hrow


class RepairRoute(Page):
    def __init__(self, app):
        super().__init__("Repair route", "Shortest route from the Gulberg depot to the most urgent ticket")
        self.add_note()
        f, l = card("Route map")
        self.g = GraphView()
        l.addWidget(self.g)
        rf, rl = card("Stops")
        rf.setFixedWidth(360)
        self.steps = ListBox()
        rl.addWidget(self.steps)
        rl.addStretch()
        self.lay.addLayout(hrow((f, 1), (rf, 0), gap=18))
        self.finish()

    def refresh(self):
        q = top_ticket()
        self.g.hl, self.g.hn = set(), {"GB"}
        if not q:
            self.msg("No open tickets, so no route is needed.", kind="ok")
            self.steps.set([("No open tickets.", "ok", None)])
        else:
            p, km = route("GB", q[0])
            self.g.hl = {frozenset((p[i - 1], p[i])) for i in range(1, len(p))}
            self.g.hn = set(p)
            self.msg(f"Route to {AREAS[q[0]][0]}: {km:.1f} km", kind="warn")
            self.steps.set([(AREAS[k][0] + ("  (depot)" if i == 0 else ""), "primary",
                             (f"{km:.1f} km", "ok") if i == len(p) - 1 else None) for i, k in enumerate(p)])
        self.g.update()
