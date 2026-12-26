"""Nearest Power screen."""

from data.seed_data import AREAS, S
from services.network import dijkstra, route
from services.planner import has_power, hhmm
from ui.base_page import Page
from ui.graph_view import GraphView
from ui.widgets import ListBox, card, hrow


class Near(Page):
    def __init__(self, app):
        super().__init__("Nearest power", "No electricity? Find the closest area that has it")
        self.add_note()
        f, l = card("Area map", "Distances in km along the feeder network")
        self.g = GraphView()
        l.addWidget(self.g)
        rf, rl = card("Your route")
        rf.setFixedWidth(360)
        self.steps = ListBox()
        rl.addWidget(self.steps)
        rl.addStretch()
        self.lay.addLayout(hrow((f, 1), (rf, 0), gap=18))
        self.finish()

    def refresh(self):
        s, t = S["area"], S["t"]
        self.g.hl, self.g.hn = set(), {s}
        if has_power(s, t):
            self.msg(f"{AREAS[s][0]} has power at {hhmm(t)}. You can stay here.", kind="ok")
            self.steps.set([("You already have electricity. No trip needed.", "ok", None)])
        else:
            d, _ = dijkstra(s)
            c = [k for k in AREAS if k != s and has_power(k, t)]
            if not c:
                self.msg("No area has power right now.", True)
                self.steps.set([("No area has power right now.", "bad", None)])
            else:
                b = min(c, key=lambda k: d[k])
                p, km = route(s, b)
                self.g.hl = {frozenset((p[i - 1], p[i])) for i in range(1, len(p))}
                self.g.hn = set(p)
                self.msg(f"Nearest power: {AREAS[b][0]}, {km:.1f} km away", kind="warn")
                self.steps.set([(AREAS[k][0], "primary",
                                 ("Start", "neutral") if i == 0 else (f"{km:.1f} km", "ok") if i == len(p) - 1 else None) for i, k in enumerate(p)])
        self.g.update()
