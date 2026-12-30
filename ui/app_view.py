"""Main window after login: sidebar, menus, top bar."""

from PyQt5.QtWidgets import QApplication, QButtonGroup, QComboBox, QFrame, QHBoxLayout, QPushButton, QScrollArea, QSlider, QStackedWidget, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer, Qt
from data.seed_data import AREAS, OUT, S
from services.fault_flow import top_ticket
from services.favourites import touch_area
from services.network import fault_areas
from services.planner import has_power, hhmm
from services.reminders import all_reminders
from ui.admin.activity_log import LogBackup
from ui.admin.analytics import Analytics
from ui.admin.announcements import Announce
from ui.admin.areas_feeders import Feeders
from ui.admin.cable_planner import Cables
from ui.admin.fault_dashboard import FaultDashboard
from ui.admin.overview import Overview
from ui.admin.schedules import Schedules
from ui.admin.sorting_lab import SortLab
from ui.admin.users import Users
from ui.services_page import ServicesPage
from ui.technician.fault_map import FaultMap
from ui.technician.my_tickets import Tickets
from ui.technician.repair_route import RepairRoute
from ui.technician.update_status import UpdateStatus
from ui.theme import C, THEME, THEMES, build_style
from ui.user.favourites import Favs
from ui.user.inbox import Inbox
from ui.user.my_day import MyDay
from ui.user.my_home import Home
from ui.user.nearest_power import Near
from ui.user.profile import Profile
from ui.user.reminders import Reminders
from ui.user.report_outage import Report
from ui.user.ups_planner import Ups
from ui.widgets import Alert, lab, pill


MENUS = {"User": [("Services", ServicesPage, "All services"),
                  ("My day", MyDay, "Plan your tasks around today's power cuts"),
                  ("My Home", Home, "Log real outages and compare them with the official timetable"),
                  ("UPS planner", Ups, "Choose which devices stay on when the power is out"),
                  ("Nearest power", Near, "Find the closest area that has electricity right now"),
                  ("Report outage", Report, "Tell us your area has no power. Connected reports reveal faults"),
                  ("Inbox", Inbox, "Read your alerts, oldest first"),
                  ("Reminders", Reminders, "Set reminders and get nudged before each outage"),
                  ("Favourites", Favs, "Watch your favourite areas and jump back to recent ones"),
                  ("Profile", Profile, "Change your password and personal settings")],
         "Technician": [("Services", ServicesPage, "All services"),
                        ("My tickets", Tickets, "Repair queue with the most severe job on top"),
                        ("Fault map", FaultMap, "See which areas reported no power and where they connect"),
                        ("Repair route", RepairRoute, "Shortest route from the depot to the most urgent ticket"),
                        ("Update status", UpdateStatus, "Close the top ticket and tell the users")],
         "Admin": [("Services", ServicesPage, "All services"),
                   ("Overview", Overview, "System numbers and the latest activity"),
                   ("Schedules", Schedules, "Search an area, then add or delete its outage slots"),
                   ("Areas and feeders", Feeders, "Area directory and the cables between areas"),
                   ("Fault dashboard", FaultDashboard,
                    "Add or clear reports on the map and confirm a fault"),
                   ("Cable planner", Cables, "Cheapest cable layout that connects every area"),
                   ("Users", Users, "Search, add and delete accounts"),
                   ("Analytics", Analytics, "Rank areas by outage hours"),
                   ("Sorting lab", SortLab, "Race all 7 sorts on the same numbers"),
                   ("Announcements", Announce, "Send a message to every user's inbox"),
                   ("Activity log", LogBackup, "Full activity log, backup and restore")]}


class AppView(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.pages, self.grp = win, [], None
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        # ---- sidebar
        self.side = QFrame()
        self.side.setObjectName("side")
        self.side.setFixedWidth(284)
        sl = QVBoxLayout(self.side)
        sl.setContentsMargins(16, 26, 16, 18)
        sl.setSpacing(4)
        bt = QVBoxLayout()
        bt.setContentsMargins(8, 0, 0, 0)
        bt.setSpacing(0)
        bt.addWidget(lab("PowerPlan", "brand"))
        bar = QFrame()
        bar.setObjectName("brandbar")
        bar.setFixedSize(56, 4)
        bt.addSpacing(2)
        bt.addWidget(bar)
        bt.addSpacing(8)
        bt.addWidget(lab("Smart load-shedding assistant", "brandsub"))
        sl.addLayout(bt)
        sl.addSpacing(26)
        sl.addWidget(lab("MENU", "navsec"))
        sl.addSpacing(4)
        navw = QWidget()
        navw.setObjectName("navwrap")
        self.navbox = QVBoxLayout(navw)
        self.navbox.setContentsMargins(0, 0, 0, 0)
        self.navbox.setSpacing(3)
        self.navbox.setAlignment(Qt.AlignTop)
        self.nsa = QScrollArea()
        self.nsa.setWidgetResizable(True)
        self.nsa.setFrameShape(QFrame.NoFrame)
        self.nsa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.nsa.setWidget(navw)
        self.nsa.setStyleSheet("#navwrap{background:transparent;}")
        self.nsa.viewport().setAutoFillBackground(False)
        sl.addWidget(self.nsa, 1)
        uf = QFrame()
        uf.setObjectName("sideuser")
        ul = QHBoxLayout(uf)
        ul.setContentsMargins(12, 12, 12, 12)
        ul.setSpacing(10)
        self.av = lab("", "avatar")
        self.av.setFixedSize(40, 40)
        self.av.setAlignment(Qt.AlignCenter)
        ul.addWidget(self.av)
        un = QVBoxLayout()
        un.setSpacing(0)
        self.un, self.ur = lab("", "sidename"), lab("", "siderole")
        un.addWidget(self.un)
        un.addWidget(self.ur)
        ul.addLayout(un, 1)
        out = QPushButton("Log out")
        out.setObjectName("logout")
        out.setCursor(Qt.PointingHandCursor)
        out.clicked.connect(win.logout)
        ul.addWidget(out)
        sl.addWidget(uf)
        outer.addWidget(self.side)
        # ---- right
        right = QWidget()
        right.setObjectName("content")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.setSpacing(0)
        top = QFrame()
        top.setObjectName("top")
        top.setFixedHeight(72)
        tl = QHBoxLayout(top)
        tl.setContentsMargins(28, 0, 22, 0)
        tl.setSpacing(12)
        self.arealab = lab("Area", "topl")
        self.area = QComboBox()
        self.area.setMinimumWidth(180)
        for k in AREAS:
            self.area.addItem(AREAS[k][0], k)
        self.area.currentIndexChanged.connect(self.set_area)
        self.status = pill("", "ok")
        tl.addWidget(self.arealab)
        tl.addWidget(self.area)
        tl.addWidget(self.status)
        tl.addStretch()
        tl.addWidget(lab("Time", "topl"))
        self.play = QPushButton("Play")
        self.play.setObjectName("tbtn")
        self.play.setCursor(Qt.PointingHandCursor)
        self.play.setToolTip("Play the day")
        self.play.setMinimumWidth(84)
        self.play.clicked.connect(self.toggle_play)
        self.sl2 = QSlider(Qt.Horizontal)
        self.sl2.setRange(24, 88)
        self.sl2.setValue(42)
        self.sl2.setFixedWidth(150)
        self.sl2.setFixedHeight(30)
        self.sl2.valueChanged.connect(self.set_time)
        self.tchip = lab("", "timechip")
        self.tchip.setFixedHeight(40)
        self.tchip.setMinimumWidth(84)
        self.tchip.setAlignment(Qt.AlignCenter)
        for w in (self.play, self.sl2, self.tchip):
            tl.addWidget(w)
        tl.addSpacing(8)
        self.bell = QPushButton("Inbox")
        self.bell.setObjectName("tbtn")
        self.bell.setCursor(Qt.PointingHandCursor)
        self.bell.setToolTip("Open the inbox")
        self.bell.setMinimumWidth(104)
        self.bell.clicked.connect(lambda: self.go(next((i for i, m in enumerate(MENUS["User"]) if m[0] == "Inbox"), 0)))
        self.theme = QPushButton("Dark mode")
        self.theme.setObjectName("tbtn")
        self.theme.setCursor(Qt.PointingHandCursor)
        self.theme.setToolTip("Switch light / dark")
        self.theme.setMinimumWidth(128)
        self.theme.clicked.connect(self.toggle_theme)
        tl.addWidget(self.bell)
        tl.addWidget(self.theme)
        rv.addWidget(top)
        sb = QHBoxLayout()
        sb.setContentsMargins(36, 18, 36, 0)
        self.strip = Alert(False)
        sb.addWidget(self.strip)
        rv.addLayout(sb)
        self.stack = QStackedWidget()
        rv.addWidget(self.stack, 1)
        outer.addWidget(right, 1)
        self.timer = QTimer(self)
        self.timer.setInterval(170)
        self.timer.timeout.connect(self.tick)
        self.sync_buttons()

    def sync_buttons(self):
        self.theme.setText("Light mode" if THEME[0] == "dark" else "Dark mode")
        self.play.setText("Pause" if self.timer.isActive() else "Play")

    def toggle_theme(self):
        THEME[0] = "dark" if THEME[0] == "light" else "light"
        C.clear()
        C.update(THEMES[THEME[0]])
        QApplication.instance().setStyleSheet(build_style())
        self.sync_buttons()
        self.refresh()
        for w in self.window().findChildren(QWidget):
            w.update()

    def toggle_play(self):
        if self.timer.isActive():
            self.timer.stop()
        else:
            if self.sl2.value() >= self.sl2.maximum():
                self.sl2.setValue(self.sl2.minimum())
            self.timer.start()
        self.sync_buttons()

    def tick(self):
        if self.sl2.value() >= self.sl2.maximum():
            self.timer.stop()
            self.sync_buttons()
        else:
            self.sl2.setValue(self.sl2.value() + 1)

    def go(self, i):
        if self.grp and self.grp.button(i):
            self.grp.button(i).setChecked(True)
            self.stack.setCurrentIndex(i)
            self.nsa.ensureWidgetVisible(self.grp.button(i))

    def load(self, role):
        while self.navbox.count():
            old = self.navbox.takeAt(0).widget()
            old.setParent(None)
            old.deleteLater()
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self.pages, self.grp = [], QButtonGroup(self)
        for i, (name, cls, desc) in enumerate(MENUS[role]):
            pg = cls(self)
            self.pages.append(pg)
            self.stack.addWidget(pg)
            b = QPushButton(name)
            b.setObjectName("nav")
            b.setCursor(Qt.PointingHandCursor)
            b.setCheckable(True)
            self.grp.addButton(b, i)
            self.navbox.addWidget(b)
            b.setChecked(i == 0)
        self.grp.buttonClicked[int].connect(self.stack.setCurrentIndex)
        self.stack.setCurrentIndex(0)
        self.un.setText(S["user"].title())
        self.ur.setText(role)
        self.av.setText(S["user"][:1].upper())
        for w in (self.area, self.arealab, self.status):
            w.setVisible(role == "User")
        self.bell.setVisible(role == "User")
        if role == "User":
            i = self.area.findData(S["settings"].get("default_area", "JT"))
            if i >= 0:
                self.area.setCurrentIndex(i)
        touch_area(S["area"])
        self.set_time(self.sl2.value())

    def set_area(self):
        S["area"] = self.area.currentData()
        touch_area(S["area"])
        self.refresh()

    def set_time(self, v):
        S["t"] = v / 4
        self.tchip.setText(hhmm(S["t"]))
        self.refresh()

    def alert_strip(self):
        r, m = S["role"], None
        if r == "User":
            k, t, bad = S["area"], S["t"], fault_areas()
            nx = next((a for a, b in OUT[k] if a > t), None)
            ob = next((b for a, b in OUT[k] if a <= t < b), None)
            if k in bad:
                m = (f"Feeder fault in {AREAS[k][0]}. Technicians have been alerted. Please stay safe.", "danger")
            elif ob:
                m = (f"Power is off in {AREAS[k][0]}. It returns at {hhmm(ob)}.", "warn")
            elif nx is not None and nx - t <= 1:
                m = (f"Power cut in {round((nx - t) * 60)} minutes. Charge your phone and laptop now.", "info")
            else:
                due = [x for x in all_reminders(k) if 0 <= t - x["t"] < .26]
                if due:
                    m = ("Reminder: " + due[-1]["text"], "info")
            if not S["settings"].get("alerts", True):
                m = None
        elif r == "Technician" and top_ticket():
            q = top_ticket()
            m = (f"{len(S['tix'])} open repair ticket(s). Most urgent: {AREAS[q[0]][0]} (severity {q[1]}).", "warn")
        elif r == "Admin" and fault_areas():
            m = ("Feeder fault suspected: " + ", ".join(AREAS[k][0] for k in fault_areas()) + ". Open the Fault dashboard to confirm.", "danger")
        self.strip.show_msg(*m) if m else self.strip.hide()

    def refresh(self):
        for p in self.pages:
            p.refresh()
        self.alert_strip()
        k, t = S["area"], S["t"]
        on = has_power(k, t)
        self.status.setText("Power on" if on else "Outage")
        self.status.setProperty("kind", "ok" if on else "out")
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        n = len(S["inbox"])
        self.bell.setText(f"Inbox ({n})" if n else "Inbox")
