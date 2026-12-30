"""Sorting Lab screen."""

import random
import time
from PyQt5.QtWidgets import QApplication, QComboBox, QHeaderView
from PyQt5.QtCore import Qt
from data.seed_data import S
from dsa.sorting import COMPLEXITY, SORTS
from ui.base_page import Page
from ui.charts import BarChart
from ui.widgets import btn, card, cellw, field, fill, hrow, lab, pill, table


APP_DATA = "App data: outage minutes"


class SortLab(Page):
    """ADMIN. All seven sorts on the same data, four data shapes."""
    NOTE = {"Random": "Random data: the O(n^2) sorts fall far behind, counting, radix and bucket win.",
            "Nearly sorted": "Nearly sorted data: insertion sort is almost linear here, bubble and selection still do all their work.",
            "Reversed": "Reversed data is the worst case for bubble and insertion sort.",
            "Few values (1, 2, 3)": "Only three different values, like the urgency levels: counting sort needs just one pass and three counters.",
            APP_DATA: "These are the lengths of the outages logged in My Home, so the longest cuts can be found."}

    def __init__(self, app):
        super().__init__("Sorting lab", "All seven sorts race on exactly the same numbers")
        self.add_note()
        f, l = card("Set up the race")
        self.size = QComboBox()
        self.size.addItems(["500", "1000", "2000", "3000"])
        self.size.setCurrentIndex(2)
        self.kind = QComboBox()
        self.kind.addItems(list(self.NOTE))
        # app records have their own count, so the size box is switched off for them
        self.kind.currentTextChanged.connect(lambda t: self.size.setEnabled(t != APP_DATA))
        run = btn("Run the race", "primary")
        run.clicked.connect(self.run)
        l.addLayout(hrow((field("How many numbers", self.size), 1), (field("Shape of the data", self.kind), 1), (run, 0), gap=18))
        self.lay.addWidget(f)
        cf, cl = card("Time taken", "Shorter bar = faster. Every result is checked against Python's own sort")
        self.bars = BarChart()
        self.bars.hot = False
        cl.addWidget(self.bars)
        self.out = lab("Press 'Run the race' to start.", "rowt", True)
        cl.addWidget(self.out)
        tf, tl = card("Results")
        self.t = table(["Algorithm", "Complexity", "Time (ms)", "Result"])
        hh = self.t.horizontalHeader()
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        self.t.setColumnWidth(2, 130)
        hh.setSectionResizeMode(3, QHeaderView.Fixed)
        self.t.setColumnWidth(3, 130)
        tl.addWidget(self.t)
        self.lay.addWidget(cf)
        self.lay.addWidget(tf)
        self.finish()

    def run(self):
        n, kind = int(self.size.currentText()), self.kind.currentText()
        data = [random.randrange(1000) for _ in range(n)]
        if kind == APP_DATA:
            data = [round((e["b"] - e["a"]) * 60) for e in S["home"]]
            n = len(data)
            if not n:
                return self.msg("No outages are logged yet. Add some in My Home first.", True)
        if kind == "Nearly sorted":
            data.sort()
            for _ in range(max(1, n // 50)):
                i, j = random.randrange(n), random.randrange(n)
                data[i], data[j] = data[j], data[i]
        elif kind == "Reversed":
            data.sort(reverse=True)
        elif kind.startswith("Few"):
            data = [random.choice((1, 2, 3)) for _ in range(n)]
        want, rows = sorted(data), []
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            for name, fn in SORTS:
                t0 = time.perf_counter()
                r = fn(data)
                rows.append((name, (time.perf_counter() - t0) * 1000, r == want))
        finally:
            QApplication.restoreOverrideCursor()
        rows.sort(key=lambda x: x[1])
        best, worst = rows[0], rows[-1]
        self.bars.set([(f"{nm} sort", ms, f"{ms:.1f} ms") for nm, ms, _ in rows])
        fill(self.t, [(f"{nm} sort", COMPLEXITY[nm], f"{ms:.2f}",
                       cellw(pill("Fastest", "ok") if nm == best[0] else pill("Correct", "neutral") if ok else pill("Wrong", "bad")))
                      for nm, ms, ok in rows], 52)
        self.msg(f"{n:,} numbers sorted by 7 algorithms. All results correct." if all(x[2] for x in rows) else "A sort gave a wrong result. Check it.",
                 kind="ok" if all(x[2] for x in rows) else "danger")
        self.out.setText(f"Fastest: {best[0]} sort, {best[1]:.2f} ms. Slowest: {worst[0]} sort, {worst[1]:.1f} ms "
                         f"({worst[1] / max(best[1], .001):.0f} times slower). {self.NOTE[kind]}"
                         + (f"\nSorted minutes: {', '.join(map(str, want[-20:]))}" if kind == APP_DATA else ""))
