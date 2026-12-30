"""Ups Planner screen."""

from PyQt5.QtWidgets import QSlider
from PyQt5.QtCore import Qt
from data.seed_data import DEVICES
from services.ups import plan_ups
from ui.base_page import Page
from ui.charts import Ring
from ui.widgets import Stat, card, cellw, field, fill, hrow, lab, pill, table


class Ups(Page):
    def __init__(self, app):
        super().__init__("UPS planner", "Choose what to keep running when the power is out")
        f, l = card("Your setup")
        self.bat = QSlider(Qt.Horizontal)
        self.bat.setRange(50, 400)
        self.bat.setValue(200)
        self.hrs = QSlider(Qt.Horizontal)
        self.hrs.setRange(2, 8)
        self.hrs.setValue(4)
        self.l1, self.l2 = lab("", "ct"), lab("", "ct")
        l.addLayout(hrow(field("Battery capacity", self.bat), self.l1, field("Outage length", self.hrs), self.l2, gap=24))
        self.lay.addWidget(f)
        self.s1 = Stat("Backup time", "primary")
        self.s2 = Stat("Load kept on", "warn")
        self.s3 = Stat("Devices kept on", "ok")
        self.lay.addLayout(hrow(self.s1, self.s2, self.s3))
        tf, tl = card("Devices", "Highest priority first. Whatever does not fit is switched off")
        self.t = table(["Device", "Power draw", "Decision"])
        tl.addWidget(self.t)
        self.why = lab("", "hint", True)
        tl.addWidget(self.why)
        rf, rl = card("Coverage", "Backup time against the outage")
        self.ring = Ring(170)
        rl.addWidget(self.ring, 0, Qt.AlignCenter)
        self.cov = lab("", "hint", True)
        self.cov.setAlignment(Qt.AlignCenter)
        rl.addWidget(self.cov)
        rl.addStretch()
        self.lay.addLayout(hrow((tf, 3), (rf, 2), gap=18))
        self.bat.valueChanged.connect(self.refresh)
        self.hrs.valueChanged.connect(self.refresh)
        self.finish()

    def refresh(self):
        b, h, tot, rows, on = self.bat.value(), self.hrs.value() / 2, 0, [], 0
        self.l1.setText(f"{b} Wh")
        self.l2.setText(f"{h:g} h")
        off = []
        for n, w, keep, before in plan_ups(b, h):
            if not keep:
                off.append((n, w, before))
            tot += w if keep else 0
            on += keep
            rows.append((n, f"{w} W", cellw(pill("Keep on", "ok") if keep else pill("Turn off", "bad"))))
        fill(self.t, rows)
        self.why.setText("\n".join(f"{n} ({w} W) stays off: with it the battery would last only {round(b / (t0 + w) * 60) // 60} h "
                                    f"{round(b / (t0 + w) * 60) % 60} min." for n, w, t0 in off))
        m = round(b / tot * 60) if tot else 0
        self.s1.val.setText(f"{m // 60}h {m % 60}m")
        self.s1.note.setText("on this battery")
        self.s2.val.setText(f"{tot} W")
        self.s2.note.setText("total draw")
        self.s3.val.setText(f"{on} of {len(DEVICES)}")
        self.s3.note.setText("running on backup")
        need = h * 60
        ok = m >= need
        self.ring.set(min(1, m / need) if need else 0, "ok" if ok else "warn", f"{m // 60}h {m % 60}m", f"of {h:g} h needed")
        self.cov.setText("Your backup covers the whole outage." if ok else "Backup runs out before power returns. Turn more devices off.")
