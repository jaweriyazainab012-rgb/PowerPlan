"""Analytics screen."""

from PyQt5.QtWidgets import QHeaderView
from data.seed_data import AREAS, OUT, S
from dsa.sorting import s_merge
from ui.base_page import Page
from ui.charts import BarChart
from ui.widgets import card, cellw, fill, hrow, pill, table


class Analytics(Page):
    def __init__(self, app):
        super().__init__("Analytics", "Areas ranked by outage hours today")
        f, l = card("Outage hours by area", "Ranked with merge sort")
        self.bars = BarChart()
        l.addWidget(self.bars)
        l.addStretch()
        tf, tl = card("Ranking")
        self.t = table(["Rank", "Area", "Hours", "Report"])
        hh = self.t.horizontalHeader()
        for c, wd in ((0, 70), (2, 90), (3, 140)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.t.setColumnWidth(c, wd)
        tl.addWidget(self.t)
        self.lay.addLayout(hrow((f, 1), (tf, 1), gap=18))
        self.finish()

    def refresh(self):
        ks = list(AREAS)
        keys = [round(sum(b - a for a, b in OUT[k]) * 100) * 100 + i for i, k in enumerate(ks)]  # hours*100, then area index
        order = s_merge(keys)[::-1]
        rows = [(AREAS[ks[x % 100]][0], (x // 100) / 100) for x in order]
        self.bars.set([(n, v, f"{v:g} h") for n, v in rows])
        fill(self.t, [(r + 1, n, f"{v:g} h", cellw(pill("Reported", "warn")) if ks[order[r] % 100] in S["reports"] else "-") for r, (n, v) in enumerate(rows)], 44)
