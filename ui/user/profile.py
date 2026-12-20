"""Profile screen."""

from PyQt5.QtWidgets import QCheckBox, QComboBox, QLineEdit, QVBoxLayout
from PyQt5.QtCore import Qt
from data.seed_data import AREAS, S
from services.activity_log import L
from services.auth import USERS, check_pw, new_user
from ui.base_page import Page
from ui.widgets import ListBox, btn, card, field, hrow


class Profile(Page):
    """USER. Account, password change and personal settings."""
    def __init__(self, app):
        super().__init__("Profile and settings", "Your account, your password and how PowerPlan behaves for you")
        self.app = app
        self.add_note()
        af, al = card("Account")
        self.who = ListBox()
        al.addWidget(self.who)
        pf, pl = card("Change password", "Stored as a salted hash, never as plain text")
        self.old, self.new, self.new2 = QLineEdit(), QLineEdit(), QLineEdit()
        for e, ph in ((self.old, "Current password"), (self.new, "New password (6+ characters)"), (self.new2, "New password again")):
            e.setEchoMode(QLineEdit.Password)
            e.setPlaceholderText(ph)
        self.new2.returnPressed.connect(self.change)
        go = btn("Change password", "primary")
        go.clicked.connect(self.change)
        pl.addLayout(field("Current password", self.old))
        pl.addLayout(field("New password", self.new))
        pl.addLayout(field("Repeat new password", self.new2))
        pl.addWidget(go, 0, Qt.AlignLeft)
        left = QVBoxLayout()
        left.setSpacing(18)
        left.addWidget(af)
        left.addWidget(pf)
        left.addStretch()
        sf, sl = card("Preferences")
        self.home = QComboBox()
        for k in AREAS:
            self.home.addItem(AREAS[k][0], k)
        self.home.setCurrentIndex(max(0, self.home.findData(S["settings"].get("default_area", "JT"))))
        self.alerts = QCheckBox("Show alerts in the top bar")
        self.alerts.setChecked(S["settings"].get("alerts", True))
        self.auto = QCheckBox("Remind me 30 minutes before every outage")
        self.auto.setChecked(S["settings"].get("auto_remind", True))
        save = btn("Save preferences", "primary")
        save.clicked.connect(self.save)
        theme = btn("Switch light / dark", "ghost")
        theme.clicked.connect(app.toggle_theme)
        clr = btn("Clear recently viewed areas", "ghost")
        clr.clicked.connect(self.clear)
        sl.addLayout(field("My home area (used when you sign in)", self.home))
        sl.addWidget(self.alerts)
        sl.addWidget(self.auto)
        sl.addWidget(save)
        sl.addSpacing(8)
        sl.addWidget(theme)
        sl.addWidget(clr)
        sl.addStretch()
        self.lay.addLayout(hrow((left, 1), (sf, 1), gap=18))
        self.finish()

    def change(self):
        n = S["user"]
        p = self.new.text()
        if not check_pw(n, self.old.text()):
            return self.msg("Your current password is not correct.", True)
        if len(p) < 6:
            return self.msg("The new password needs at least 6 characters.", True)
        if p != self.new2.text():
            return self.msg("The two new passwords do not match.", True)
        if p == self.old.text():
            return self.msg("Choose a password that is different from the old one.", True)
        USERS[n] = new_user(p, USERS[n][1])
        L(f"{n} changed their password")
        for e in (self.old, self.new, self.new2):
            e.clear()
        self.msg("Password changed. Use the new one next time you sign in.", kind="ok")
        self.app.refresh()

    def save(self):
        S["settings"].update(default_area=self.home.currentData(), alerts=self.alerts.isChecked(), auto_remind=self.auto.isChecked())
        L("Preferences saved")
        self.msg("Preferences saved.", kind="ok")
        self.app.refresh()

    def clear(self):
        S["areahist"].clear()
        self.msg("Recently viewed areas cleared.", kind="info")
        self.app.refresh()

    def refresh(self):
        n = S["user"] or ""
        self.who.set([(f"Username: {n}", "primary", None), (f"Role: {S['role']}", "primary", None),
                      (f"Viewing: {AREAS[S['area']][0]}", "primary", None),
                      (f"Favourite areas: {len(S['fav'])}", "muted", None)])
