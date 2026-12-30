"""Schedules screen."""

from PyQt5.QtWidgets import QComboBox, QLineEdit
from PyQt5.QtCore import Qt
from data.seed_data import AREAS, OUT
from services.activity_log import L
from services.planner import hhmm
from services.schedules import add_slot, delete_slot
from ui.base_page import Page
from ui.widgets import btn, card, cellw, field, fill, hrow, spin, table


class Schedules(Page):
    def __init__(self, app):
        super().__init__("Schedule manager", "Search an area, then add or delete its outage slots")
        self.app = app
        f, l = card()
        self.q = QLineEdit()
        self.q.setPlaceholderText("Search area by name")
        self.q.textChanged.connect(self.search)
        self.cb = QComboBox()
        self.cb.setMinimumWidth(240)
        self.cb.currentIndexChanged.connect(self.refresh)
        l.addLayout(hrow((self.q, 2), (self.cb, 1)))
        self.lay.addWidget(f)
        self.add_note()
        tf, tl = card("Outage slots", "Kept in time order")
        self.t = table(["Outage slot", "Length", ""])
        tl.addWidget(self.t)
        af, al = card("Add an outage")
        self.a, self.b = spin(6, 22, 13, .5), spin(6, 22, 14, .5)
        add = btn("Add outage", "primary")
        add.clicked.connect(self.add)
        al.addLayout(hrow(field("From (hour)", self.a), field("To (hour)", self.b)))
        al.addWidget(add)
        al.addStretch()
        af.setFixedWidth(360)
        self.lay.addLayout(hrow((tf, 1), (af, 0), gap=18))
        self.search()
        self.finish()

    def search(self):
        q = self.q.text().strip().lower()
        self.cb.blockSignals(True)
        self.cb.clear()
        for k in AREAS:
            if AREAS[k][0].lower().startswith(q):
                self.cb.addItem(AREAS[k][0], k)
        self.cb.blockSignals(False)
        self.refresh()

    def add(self):
        k, a, b = self.cb.currentData(), self.a.value(), self.b.value()
        if not k:
            return self.msg("Pick an area first.", True)
        if not a < b:
            return self.msg("The end time must be after the start time.", True)
        if not add_slot(k, a, b):            # AVL tree: checks the neighbouring slots, keeps time order
            return self.msg("This slot overlaps an existing outage. Change the times or delete the old slot.", True)
        L(f"Added outage {hhmm(a)}-{hhmm(b)} in {AREAS[k][0]}")
        self.msg(f"Added {hhmm(a)} - {hhmm(b)} to {AREAS[k][0]}", kind="ok")
        self.app.refresh()

    def delete(self, i):
        k = self.cb.currentData()
        if not k or not 0 <= i < len(OUT[k]):   # stale button (double click, or the search matched no area)
            return self.app.refresh()
        a, b = OUT[k][i]
        delete_slot(k, a)
        L(f"Deleted outage {hhmm(a)}-{hhmm(b)} in {AREAS[k][0]}")
        self.app.refresh()

    def refresh(self):
        k = self.cb.currentData()
        rows = OUT[k] if k else []
        out = []
        for i, (a, b) in enumerate(rows):
            d = btn("Delete", "dghost")
            d.clicked.connect(lambda _, n=i: self.delete(n))
            out.append((f"{hhmm(a)} - {hhmm(b)}", f"{b - a:g} h", cellw(d, Qt.AlignRight)))
        fill(self.t, out, 50)
