"""Areas Feeders screen."""

from PyQt5.QtWidgets import QComboBox, QHeaderView, QLineEdit
from PyQt5.QtCore import Qt
from data.seed_data import AREAS, EDGES, OUT
from services.activity_log import L
from services.directory import search_areas
from services.network import connected
from ui.base_page import Page
from ui.widgets import btn, card, cellw, field, fill, hrow, spin, table


class Feeders(Page):
    """ADMIN. Area directory (search by name) and the feeder lines.  DSA: BST for the directory, undirected weighted graph."""
    def __init__(self, app):
        super().__init__("Areas and feeders", "The area directory and the cables that connect the areas")
        self.app = app
        f, l = card()
        self.q = QLineEdit()
        self.q.setPlaceholderText("Search area by name")
        self.q.textChanged.connect(self.refresh)
        l.addWidget(self.q)
        self.lay.addWidget(f)
        self.add_note()
        af, al = card("Areas", "Search the directory by name")
        self.at = table(["Area", "Code", "Feeders", "Outage h"])
        al.addWidget(self.at)
        ff, fl = card("Feeder lines", "Distance in km. The network must stay connected")
        self.ft = table(["From", "To", "Distance", ""])
        hh = self.ft.horizontalHeader()
        for c, wd in ((2, 150), (3, 150)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.ft.setColumnWidth(c, wd)
        fl.addWidget(self.ft)
        self.lay.addWidget(af)
        self.lay.addWidget(ff)
        nf, nl = card("Add a feeder line")
        self.a, self.b = QComboBox(), QComboBox()
        for k in AREAS:
            self.a.addItem(AREAS[k][0], k)
            self.b.addItem(AREAS[k][0], k)
        self.b.setCurrentIndex(1)
        self.km = spin(.1, 30, 2, .1, " km")
        add = btn("Add feeder", "primary")
        add.clicked.connect(self.add)
        nl.addLayout(hrow(field("From", self.a), field("To", self.b), field("Distance", self.km)))
        nl.addWidget(add, 0, Qt.AlignLeft)
        self.lay.addWidget(nf)
        self.finish()

    def add(self):
        a, b, km = self.a.currentData(), self.b.currentData(), round(self.km.value(), 1)
        if a == b:
            return self.msg("Pick two different areas.", True)
        if any({x, y} == {a, b} for x, y, _ in EDGES):
            return self.msg("These two areas are already connected.", True)
        EDGES.append((a, b, km))
        L(f"Feeder added: {AREAS[a][0]} - {AREAS[b][0]} ({km:g} km)")
        self.msg(f"Feeder added: {AREAS[a][0]} to {AREAS[b][0]}, {km:g} km.", kind="ok")
        self.app.refresh()

    def delete(self, i):
        if not 0 <= i < len(EDGES):          # stale button (for example a double click)
            return self.app.refresh()
        a, b, w = EDGES[i]
        if not connected(EDGES[:i] + EDGES[i + 1:]):
            return self.msg(f"Cannot remove {AREAS[a][0]} - {AREAS[b][0]}: part of the network would be cut off.", True)
        EDGES.pop(i)
        L(f"Feeder removed: {AREAS[a][0]} - {AREAS[b][0]}")
        self.msg(f"Feeder removed: {AREAS[a][0]} to {AREAS[b][0]}.", kind="ok")
        self.app.refresh()

    def refresh(self):
        q = self.q.text().strip().lower()
        rows = [(AREAS[k][0], k, sum(1 for a, b, _ in EDGES if k in (a, b)), f"{sum(y - x for x, y in OUT[k]):g}")
                for k in search_areas(q)]   # BST directory, in-order by name
        fill(self.at, rows, 50, "No area matches")
        out = []
        for i, (a, b, w) in enumerate(EDGES):
            d = btn("Delete", "dghost")
            d.clicked.connect(lambda _, n=i: self.delete(n))
            out.append((AREAS[a][0], AREAS[b][0], f"{w:g} km", cellw(d, Qt.AlignRight)))
        fill(self.ft, out, 50)
