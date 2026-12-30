"""My Home screen."""

import csv
from datetime import datetime
from PyQt5.QtWidgets import QAbstractSpinBox, QComboBox, QFileDialog, QHeaderView, QTimeEdit
from PyQt5.QtCore import QTime, Qt
from data.seed_data import AREAS, S
from services.activity_log import L
from services.home_journal import home_date, home_overlaps, home_split, home_summary
from services.planner import hhmm
from ui.base_page import Page
from ui.charts import HourStrip
from ui.widgets import Stat, btn, card, cellw, field, fill, hrow, lab, pill, table


def now_hours():
    """The computer's real time in hours, to the minute."""
    n = datetime.now()
    return n.hour + n.minute / 60


class Home(Page):
    """My Home: personal outage journal.  Real outages vs the official timetable."""
    def __init__(self, app):
        super().__init__("My Home", "Your own outage journal. See what really happened, not just what was scheduled")
        self.app = app
        b = btn("Export report", "ghost")
        b.clicked.connect(self.export)
        self.actions.addWidget(b)
        self.s = [Stat("Outages logged", "primary"), Stat("Hours without power", "out"),
                  Stat("Outside the timetable", "bad"), Stat("Highest-risk hour", "warn")]
        self.lay.addLayout(hrow(*self.s))
        self.add_note()
        hf, hl = card("When your power fails", "Outage minutes by hour of the day")
        self.cmp = lab("", "csub")
        hl.addWidget(self.cmp)
        self.strip = HourStrip()
        hl.addWidget(self.strip)
        self.insight = lab("", "rowt", True)
        hl.addWidget(self.insight)
        self.lay.addWidget(hf)

        jf, jl = card("Outage journal", "Newest first. Each entry is checked against the official timetable")
        self.t = table(["Date", "From", "To", "Length", "Type", ""])
        for col, wd in ((4, 178), (5, 124)):
            self.t.horizontalHeader().setSectionResizeMode(col, QHeaderView.Fixed)
            self.t.setColumnWidth(col, wd)
        jl.addWidget(self.t)

        lf, ll = card("Log an outage")
        self.live_btn = btn("Power just went out", "primary")
        self.live_btn.clicked.connect(self.live)
        ll.addWidget(self.live_btn)
        self.live_hint = lab("One tap when it goes, one tap when it is back. Uses the clock above.", "hint", True)
        ll.addWidget(self.live_hint)
        ll.addWidget(lab("Or add one you missed", "hint"))
        self.day = QComboBox()
        self.day.addItems(["Today", "Yesterday"] + [f"{i} days ago" for i in range(2, 7)])
        # the form starts on the last hour, never on a time that is still to come
        now = QTime.currentTime()
        start = QTime(now.hour() - 1, now.minute()) if now.hour() else QTime(0, 0)
        self.a, self.bb = QTimeEdit(start), QTimeEdit(QTime(now.hour(), now.minute()))
        for w in (self.a, self.bb):
            w.setDisplayFormat("HH:mm")
            w.setButtonSymbols(QAbstractSpinBox.NoButtons)
        ll.addLayout(field("Day", self.day))
        ll.addLayout(hrow(field("From", self.a), field("To", self.bb)))
        add = btn("Add to journal", "ghost")
        add.clicked.connect(self.add)
        ll.addWidget(add)
        ll.addStretch()
        lf.setFixedWidth(360)
        self.lay.addLayout(hrow((jf, 1), (lf, 0), gap=18))
        self.finish()

    def entry(self, d, a, b):
        e = dict(d=d, a=a, b=b)
        if not a < b:
            self.msg("The end time must be after the start time.", True)
        elif d == 0 and b > now_hours() + .001:
            self.msg(f"{hhmm(b)} has not come yet today. Enter a past time, or choose an earlier day.", True)
        elif home_overlaps(e):
            self.msg("That overlaps another entry on the same day.", True)
        else:
            S["home"].append(e)
            sch, uns = home_split(S["area"], e)
            L(f"Home outage logged {hhmm(a)}-{hhmm(b)}")
            self.msg("Logged. Matches the official timetable." if uns < .01 else
                     f"Logged. {uns * 60:.0f} min of it was NOT in the official timetable.", kind="ok" if uns < .01 else "warn")
            return True
        return False

    def add(self):
        h = lambda q: q.time().hour() + q.time().minute() / 60
        if self.entry(-self.day.currentIndex(), h(self.a), h(self.bb)):
            self.app.refresh()

    def live(self):
        if S["t"] > now_hours() + .001:
            return self.msg("The clock is showing a future time. Press 'Now' first.", True)
        if S["live"] is None:
            S["live"] = S["t"]
            self.msg(f"Outage started at {hhmm(S['t'])}. Tap again when the power is back.", kind="warn")
        else:
            a, b = S["live"], S["t"]
            if b <= a:
                return self.msg("Power-back time must be after the start time. Wait at least a minute, then tap again.", True)
            if self.entry(0, a, b):
                S["live"] = None          # a rejected entry keeps the outage running
        self.app.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save report", "my_home_outages.csv", "CSV (*.csv)")
        if path:
            self.write_csv(path)

    def write_csv(self, path):
        k, sm = S["area"], home_summary(S["area"])
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Date", "Start", "End", "Hours", "Within timetable (h)", "Outside timetable (h)"])
            for e in sm["log"]:
                s, u = home_split(k, e)
                w.writerow([home_date(e["d"]), hhmm(e["a"]), hhmm(e["b"]), f"{e['b'] - e['a']:.2f}", f"{s:.2f}", f"{u:.2f}"])
            w.writerow(["TOTAL", "", "", f"{sm['actual']:g}", f"{sm['sch_h']:g}", f"{sm['uns_h']:g}"])
        self.msg(f"Report saved: {path}", kind="ok")

    def refresh(self):
        k = S["area"]
        sm = home_summary(k)
        self.cmp.setText(f"Compared with the official timetable of {AREAS[k][0]}")
        n = len(sm["log"])
        vals = [(str(n), f"over the last {sm['span']} days"), (f"{sm['actual']:g} h", f"timetable promised {sm['official']:g} h"),
                (f"{sm['uns_h']:g} h", f"{sm['cuts']} unplanned cuts"),
                (f"{sm['risk']:02d}:00" if sm["risk"] is not None else "None", f"hit on {sm['risk_days']} of {sm['span']} days" if sm["risk"] is not None else "no extra outages")]
        for s, (v, nt) in zip(self.s, vals):
            s.val.setText(v)
            s.note.setText(nt)
        self.strip.set(sm["tot"], sm["uns"], sm["risk"])
        if sm["risk"] is not None:
            self.insight.setText(f"Beyond the official timetable your home lost {sm['uns_h']:g} h over {sm['span']} days. Cuts cluster around "
                                 f"{sm['risk']:02d}:00. Keep your UPS charged and your laptop full before then.")
        else:
            self.insight.setText("Your power has followed the official timetable. No extra outages logged.")
        rows = []
        for e in reversed(sm["log"]):
            sch, uns = home_split(k, e)
            kind = pill("Scheduled", "neutral") if uns < .01 else pill("Unscheduled", "bad") if sch < .01 else pill("Ran long", "warn")
            d = btn("Remove", "dghost")
            d.clicked.connect(lambda _, x=e: (S["home"].remove(x), self.app.refresh()))
            rows.append((home_date(e["d"]), hhmm(e["a"]), hhmm(e["b"]), f"{round((e['b'] - e['a']) * 60)} min", cellw(kind), cellw(d, Qt.AlignRight)))
        fill(self.t, rows, 50)
        live = S["live"] is not None
        self.live_btn.setObjectName("okbtn" if live else "primary")
        self.live_btn.setText("Power is back" if live else "Power just went out")
        self.live_btn.style().unpolish(self.live_btn)
        self.live_btn.style().polish(self.live_btn)
        self.live_hint.setText(f"Outage running since {hhmm(S['live'])}. Tap when the power returns." if live else
                               "One tap when it goes, one tap when it is back. Uses the clock above.")
