"""Cable Planner screen."""

from data.seed_data import AREAS, EDGES
from services.network import kruskal, prim
from ui.base_page import Page
from ui.graph_view import GraphView
from ui.widgets import ListBox, card, hrow


class Cables(Page):
    def __init__(self, app):
        super().__init__("Cable planner", "The cheapest layout that connects every area (minimum spanning tree)")
        self.add_note()
        f, l = card("Network")
        self.g = GraphView()
        l.addWidget(self.g)
        sf, sl = card("Chosen lines", "Shortest first")
        sf.setFixedWidth(360)
        self.lst = ListBox()
        sl.addWidget(self.lst)
        sl.addStretch()
        self.lay.addLayout(hrow((f, 1), (sf, 0), gap=18))
        self.finish()

    def refresh(self):
        self.g.hl, tot = kruskal()
        _, ptot = prim()
        self.msg(f"Cheapest layout: {len(self.g.hl)} lines, {tot:.1f} km in total. Kruskal and Prim agree: {abs(tot - ptot) < 1e-9}", kind="info")
        ws = {frozenset((a, b)): w for a, b, w in EDGES}
        self.lst.set([(" - ".join(AREAS[k][0] for k in sorted(e)), "primary", (f"{ws[e]:g} km", "info"))
                      for e in sorted(self.g.hl, key=lambda e: ws[e])])
        self.g.update()
