"""Reminders screen."""

from PyQt5.QtWidgets import QAbstractSpinBox, QCheckBox, QHeaderView, QLineEdit, QTimeEdit, QVBoxLayout
from PyQt5.QtCore import QTime, Qt
from data.seed_data import S
from services.activity_log import L
from services.planner import hhmm
from services.reminders import all_reminders
from ui.base_page import Page
from ui.widgets import Stat, btn, card, cellw, field, fill, hrow, pill, table


class Reminders(Page):
    """USER. Reminders ordered by time.  DSA: red-black tree (key = time), in-order walk = this list."""
    def __init__(self, app):
        super().__init__("Reminders", "Set a time and PowerPlan reminds you when the clock reaches it")
        self.app = app
        self.s1, self.s2 = Stat("Reminders set", "primary"), Stat("Next reminder", "warn")
        self.lay.addLayout(hrow(self.s1, self.s2))
        self.add_note()
        lf, ll = card("Your reminders", "Sorted by time. Automatic ones come from your outage timetable")
        self.t = table(["Time", "Reminder", "Type", ""])
        hh = self.t.horizontalHeader()
        for c, wd in ((0, 120), (2, 170), (3, 150)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.t.setColumnWidth(c, wd)
        ll.addWidget(self.t)
        af, al = card("New reminder")
        self.txt = QLineEdit()
        self.txt.setPlaceholderText("e.g. Charge the power bank")
        self.txt.returnPressed.connect(self.add)
        self.when = QTimeEdit(QTime(14, 0))
        self.when.setDisplayFormat("HH:mm")
        self.when.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.auto = QCheckBox("Also remind me 30 minutes before every outage")
        self.auto.setChecked(S["settings"].get("auto_remind", True))
        self.auto.toggled.connect(self.set_auto)
        add = btn("Add reminder", "primary")
        add.clicked.connect(self.add)
        bv = QVBoxLayout()
        bv.addStretch()
        bv.addWidget(add)
        al.addLayout(hrow((field("What to remember", self.txt), 3), (field("Time (06:00 to 22:00)", self.when), 1), (bv, 0), gap=16))
        al.addWidget(self.auto)
        self.lay.addWidget(af)
        self.lay.addWidget(lf)
        self.finish()

    def add(self):
        n = self.txt.text().strip()
        t = self.when.time().hour() + self.when.time().minute() / 60
        if not n:
            return self.msg("Type what you want to be reminded about.", True)
        if not 6 <= t <= 22:
            return self.msg("Reminders must be between 06:00 and 22:00, the hours PowerPlan plans.", True)
        if any(abs(x["t"] - t) < 1e-9 and x["text"].lower() == n.lower() for x in S["rem"]):
            return self.msg("You already have this reminder at this time.", True)
        S["rem"].append(dict(t=t, text=n))
        L(f"Reminder added: {n} at {hhmm(t)}")
        self.txt.clear()
        self.msg(f"Reminder set for {hhmm(t)}: {n}", kind="ok")
        self.app.refresh()

    def delete(self, x):
        if x in S["rem"]:
            S["rem"].remove(x)
            L("Reminder removed: " + x["text"])
        self.app.refresh()

    def set_auto(self, on):
        S["settings"]["auto_remind"] = bool(on)
        self.app.refresh()

    def refresh(self):
        self.auto.blockSignals(True)
        self.auto.setChecked(S["settings"].get("auto_remind", True))
        self.auto.blockSignals(False)
        rs, t = all_reminders(S["area"]), S["t"]
        rows = []
        for r in rs:
            d = None
            if not r["auto"]:
                d = btn("Delete", "dghost")
                d.clicked.connect(lambda _, x=r["ref"]: self.delete(x))
            rows.append((hhmm(r["t"]), r["text"], cellw(pill("Automatic", "info") if r["auto"] else pill("Mine", "neutral")),
                         cellw(d, Qt.AlignRight) if d else ""))
        fill(self.t, rows, 52, "No reminders")
        nxt = next((r for r in rs if r["t"] >= t), None)
        self.s1.val.setText(str(len(rs)))
        self.s1.note.setText(f"{sum(1 for r in rs if not r['auto'])} yours, {sum(1 for r in rs if r['auto'])} automatic")
        self.s2.val.setText(hhmm(nxt["t"]) if nxt else "None")
        self.s2.note.setText(nxt["text"] if nxt else "nothing left today")
