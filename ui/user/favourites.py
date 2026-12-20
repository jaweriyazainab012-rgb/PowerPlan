"""Favourites screen."""

from PyQt5.QtWidgets import QComboBox, QHeaderView
from data.seed_data import AREAS, S
from services.activity_log import L
from services.network import area_status
from ui.base_page import Page
from ui.widgets import ListBox, btn, btnrow, card, cellw, fill, hrow, pill, table


class Favs(Page):
    """USER. Favourite areas and recently viewed areas.  DSA: two linked lists (add, remove, move to front)."""
    def __init__(self, app):
        super().__init__("Favourite areas", "Keep an eye on the areas you care about. Recently viewed areas are remembered")
        self.app = app
        self.add_note()
        f, l = card("Add a favourite")
        self.cb = QComboBox()
        for k in AREAS:
            self.cb.addItem(AREAS[k][0], k)
        add = btn("Add to favourites", "primary")
        add.clicked.connect(self.add)
        l.addLayout(hrow((self.cb, 1), (add, 0)))
        self.lay.addWidget(f)
        tf, tl = card("Favourites", "Live status at the time on the clock")
        self.t = table(["Area", "Power", "What is next", ""])
        self.t.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self.t.setColumnWidth(1, 150)
        self.t.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.t.setColumnWidth(3, 240)
        tl.addWidget(self.t)
        hf, hl = card("Recently viewed", "Newest first. Changing the area at the top adds it here")
        self.h = ListBox()
        hl.addWidget(self.h)
        self.lay.addWidget(tf)
        self.lay.addWidget(hf)
        self.finish()

    def add(self):
        k = self.cb.currentData()
        if k in S["fav"]:
            return self.msg(f"{AREAS[k][0]} is already a favourite.", True)
        S["fav"].append(k)
        L("Favourite added: " + AREAS[k][0])
        self.msg(f"{AREAS[k][0]} added to your favourites.", kind="ok")
        self.app.refresh()

    def remove(self, k):
        if k in S["fav"]:
            S["fav"].remove(k)
            L("Favourite removed: " + AREAS[k][0])
        self.app.refresh()

    def use(self, k):
        self.app.area.setCurrentIndex(self.app.area.findData(k))
        self.msg(f"Now planning for {AREAS[k][0]}.", kind="ok")

    def refresh(self):
        rows = []
        for k in S["fav"]:
            on, txt = area_status(k, S["t"])
            o, r = btn("Use", "ghost"), btn("Remove", "dghost")
            o.clicked.connect(lambda _, x=k: self.use(x))
            r.clicked.connect(lambda _, x=k: self.remove(x))
            rows.append((AREAS[k][0], cellw(pill("Power on", "ok") if on else pill("Outage", "out")), txt, btnrow(o, r)))
        fill(self.t, rows, 60, "No favourites")
        self.h.set([(AREAS[k][0], "primary", ("Current", "info") if k == S["area"] else None) for k in S["areahist"]],
                   "No areas viewed yet.")
