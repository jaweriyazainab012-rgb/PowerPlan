"""My Day screen."""

import csv
from PyQt5.QtWidgets import QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLineEdit, QVBoxLayout
from data.seed_data import AREAS, OUT, S
from services.activity_log import L
from services.planner import has_power, hhmm, make_plan, plan_fit
from ui.base_page import Page
from ui.charts import Ring, Timeline
from ui.widgets import ListBox, Stat, btn, card, cellw, field, fill, hrow, lab, pill, spin, table


class MyDay(Page):
    def __init__(self, app):
        super().__init__("My day", "Your plan, built around today's outages")
        self.app = app
        self.s1 = Stat("Power now", "ok")
        self.s2 = Stat("Next change", "primary")
        self.s3 = Stat("Tasks planned", "warn")
        fit = QFrame()
        fit.setObjectName("card")
        fl = QHBoxLayout(fit)
        fl.setContentsMargins(18, 14, 20, 14)
        fl.setSpacing(14)
        self.ring = Ring(112)
        fl.addWidget(self.ring)
        fv = QVBoxLayout()
        fv.setSpacing(0)
        fv.addStretch()
        fv.addWidget(lab("Plan fit", "statt"))
        self.fitn = lab("", "statn", True)
        fv.addWidget(self.fitn)
        fv.addStretch()
        fl.addLayout(fv, 1)
        self.lay.addLayout(hrow(self.s1, self.s2, self.s3, fit))
        self.add_note()
        f, l = card("Today's timeline", "Green is power, grey is outage. Aqua tasks need power, dark tasks wait for the outage")
        self.tl = Timeline()
        l.addWidget(self.tl)
        self.lay.addWidget(f)

        pf, pl = card("Today's plan", "Most urgent tasks get the best slots")
        for txt, fn in (("Undo", self.undo), ("Redo", self.redo), ("Export CSV", self.export)):
            b = btn(txt, "ghost")
            b.clicked.connect(fn)
            pf.actions.addWidget(b)
        self.t = table(["Time", "Task", "Length", "Slot"])
        pl.addWidget(self.t)
        self.wait = lab("", "hint", True)
        pl.addWidget(self.wait)

        af, al = card("Add a task")
        self.name = QLineEdit()
        self.name.setPlaceholderText("e.g. Submit assignment")
        self.name.returnPressed.connect(self.add)
        self.hrs = spin(0, 8, 1, 1, " h")
        self.mins = spin(0, 55, 0, 5, " min")
        self.hrs.setDecimals(0)
        self.mins.setDecimals(0)
        self.urg = QComboBox()
        self.urg.addItems(["High", "Medium", "Low"])
        self.pw = QCheckBox("Needs electricity")
        self.pw.setChecked(True)
        add = btn("Add to my plan", "primary")
        add.clicked.connect(self.add)
        al.addLayout(field("Task name", self.name))
        al.addLayout(hrow(field("Hours", self.hrs), field("Minutes", self.mins), field("Urgency", self.urg)))
        al.addWidget(self.pw)
        al.addWidget(add)
        al.addWidget(lab("High = must be done today, Medium = can wait, Low = optional", "hint", True))

        cf, cl = card("Before the next outage")
        self.prep = ListBox()
        cl.addWidget(self.prep)
        right = QVBoxLayout()
        right.setSpacing(18)
        right.addWidget(af)
        right.addWidget(cf)
        right.addStretch()
        self.lay.addLayout(hrow((pf, 3), (right, 2), gap=18))
        self.finish()

    def add(self):
        n = self.name.text().strip()
        if not n:
            return self.msg("Type a task name first.", True)
        d = self.hrs.value() + self.mins.value() / 60
        if d <= 0:
            return self.msg("Enter the time needed, for example 0 h 30 min.", True)
        S["hist"].push([dict(x) for x in S["tasks"]])
        S["redo"].clear()
        S["tasks"].append(dict(n=n, d=d, u=3 - self.urg.currentIndex(), p=int(self.pw.isChecked())))
        self.name.clear()
        L("Task added: " + n)
        self.msg(f"Task added: {n}. Your plan has been rebuilt.", kind="ok")
        self.app.refresh()

    def undo(self):
        if not S["hist"]:
            return self.msg("Nothing to undo.", True)
        S["redo"].push([dict(x) for x in S["tasks"]])
        S["tasks"] = S["hist"].pop()
        self.msg("Last change undone.", kind="info")
        self.app.refresh()

    def redo(self):
        if not S["redo"]:
            return self.msg("Nothing to redo.", True)
        S["hist"].push([dict(x) for x in S["tasks"]])
        S["tasks"] = S["redo"].pop()
        self.msg("Change restored.", kind="info")
        self.app.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save plan", "powerplan_today.csv", "CSV (*.csv)")
        if path:
            self.write_csv(path)

    def write_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Start", "End", "Task"])
            for a, b, tk in make_plan(S["area"], S["tasks"])[0]:
                w.writerow([hhmm(a), hhmm(b), tk["n"]])
        self.msg(f"Plan saved: {path}", kind="ok")

    def refresh(self):
        k, t = S["area"], S["t"]
        plan, wait = make_plan(k, S["tasks"])
        on = has_power(k, t)
        nxt = next((a for a, b in OUT[k] if a > t), None)
        ob = next((b for a, b in OUT[k] if a <= t < b), None)
        self.s1.val.setText("ON" if on else "OFF")
        self.s1.note.setText(AREAS[k][0])
        target = nxt if on else ob
        mins = round((target - t) * 60) if target else 0
        self.s2.val.setText(f"{mins // 60}h {mins % 60}m" if target else "None")
        self.s2.note.setText("until the next power cut" if on and target else "until power returns" if target else "no more outages today")
        self.s3.val.setText(str(len(plan)))
        self.s3.note.setText(f"{len(wait)} waiting for a slot" if wait else "everything has a slot")
        fit = plan_fit(k, S["tasks"])
        self.ring.set(fit / 100, "ok" if fit >= 80 else "warn" if fit >= 50 else "bad", f"{fit}", "of 100")
        self.fitn.setText("Every task has a slot" if not wait else f"{len(wait)} task(s) could not fit today")
        fill(self.t, [(f"{hhmm(a)} - {hhmm(b)}", tk["n"], f"{round((b - a) * 60)} min",
                       cellw(pill("Power on", "ok") if tk["p"] else pill("In outage", "out"))) for a, b, tk in plan])
        self.wait.setText("Waiting for a free slot: " + ", ".join(x["n"] for x in wait) if wait else "")
        rows = []
        if on and nxt is not None:
            for a, b, tk in plan:
                if tk["p"] and t <= a < nxt:
                    rows.append((f"{tk['n']} at {hhmm(a)}", "ok", ("Do first", "info")))
            rows += [(f"Charge phone and power bank before {hhmm(nxt)}", "warn", None),
                     ("Switch router and laptop to your UPS", "primary", None)]
        elif not on and ob:
            rows = [(f"Power returns at {hhmm(ob)}", "out", None)]
            rows += [(f"{tk['n']} (no power needed) at {hhmm(a)}", "ok", None) for a, b, tk in plan if not tk["p"] and a <= ob and b > t]
        else:
            rows = [("No more outages today. Charge everything now.", "ok", None)]
        self.prep.set(rows)
        self.tl.fit()
