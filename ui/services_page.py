"""Services home screen: one tile per service with a live status line."""

from PyQt5.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout
from PyQt5.QtCore import Qt
from data.seed_data import AREAS, DEVICES, EDGES, OUT, S
from services.auth import USERS
from services.fault_flow import top_ticket
from services.network import dijkstra, fault_areas, kruskal
from services.planner import has_power, make_plan
from services.reminders import all_reminders
from ui.base_page import Page
from ui.widgets import lab


def service_live(name):
    """One short live line for each tile. Uses the same backend functions as the pages."""
    k, t = S["area"], S["t"]
    if name == "My day":
        plan, wait = make_plan(k, S["tasks"])
        return f"{len(plan)} planned, {len(wait)} waiting"
    if name == "My Home":
        return f"{len(S['home'])} outages logged"
    if name == "UPS planner":
        return f"{len(DEVICES)} devices to rank"
    if name == "Nearest power":
        if has_power(k, t):
            return "You have power here"
        d, _ = dijkstra(k)
        c = [a for a in AREAS if a != k and has_power(a, t)]
        if not c:
            return "No area has power"
        b = min(c, key=lambda a: d[a])
        return f"{AREAS[b][0]}, {d[b]:.1f} km"
    if name == "Report outage":
        return f"{len(S['reports'])} open reports"
    if name == "Inbox":
        return f"{len(S['inbox'])} waiting"
    if name == "My tickets":
        return f"{len(S['tix'])} open"
    if name == "Fault map":
        return f"{len(fault_areas())} area(s) in fault"
    if name == "Repair route":
        q = top_ticket()
        return f"Next: {AREAS[q[0]][0]}" if q else "No open tickets"
    if name == "Update status":
        q = top_ticket()
        return f"Top: {AREAS[q[0]][0]}" if q else "Nothing to close"
    if name == "Overview":
        return f"{len(AREAS)} areas, {len(USERS)} accounts"
    if name == "Schedules":
        return f"{sum(len(v) for v in OUT.values())} outage slots"
    if name == "Fault dashboard":
        return f"{len(S['reports'])} reports, {len(fault_areas())} in fault"
    if name == "Cable planner":
        return f"Cheapest layout {kruskal()[1]:.1f} km"
    if name == "Users":
        return f"{len(USERS)} accounts"
    if name == "Analytics":
        top = max(AREAS, key=lambda a: sum(y - x for x, y in OUT[a]))
        return f"Most outage hours: {AREAS[top][0]}"
    if name == "Reminders":
        return f"{len(all_reminders(k))} reminders set"
    if name == "Favourites":
        return f"{len(S['fav'])} areas saved"
    if name == "Profile":
        return f"Signed in as {S['user']}"
    if name == "Areas and feeders":
        return f"{len(AREAS)} areas, {len(EDGES)} feeders"
    if name == "Sorting lab":
        return "7 sorts to race"
    if name == "Activity log":
        return f"{len(S['log'])} events"
    if name == "Announcements":
        return f"{len(S['sent'])} sent"
    return ""


class Tile(QFrame):
    """Big clickable service box: number, name, one line of help, live status."""
    def __init__(self, num, name, desc, on_click):
        super().__init__()
        self.setObjectName("tile")
        self.on_click = on_click
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(170)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        v = QVBoxLayout(self)
        v.setContentsMargins(26, 20, 22, 20)
        v.setSpacing(6)
        top = QHBoxLayout()
        top.addWidget(lab(num, "tnum"))
        top.addStretch()
        top.addWidget(lab("OPEN", "topen"))
        v.addLayout(top)
        v.addSpacing(6)
        v.addWidget(lab(name, "tname"))
        v.addWidget(lab(desc, "tdesc", True))
        v.addStretch()
        self.live = lab("", "tlive")
        v.addWidget(self.live)
        for q in self.findChildren(QLabel):
            q.setAttribute(Qt.WA_TransparentForMouseEvents)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.on_click()


class ServicesPage(Page):
    def __init__(self, app):
        role = S["role"]
        super().__init__("Services", f"{S['user'].title()}, you are signed in as {role}. Pick a service to open it.")
        self.app = app
        from ui.app_view import MENUS   # imported here because app_view also imports this page
        items = MENUS[role][1:]
        cols = 2 if len(items) <= 4 else 3
        g = QGridLayout()
        g.setSpacing(22)
        self.tiles = []
        for n, (name, cls, desc) in enumerate(items):
            t = Tile(f"{n + 1:02d}", name, desc, lambda i=n + 1: app.go(i))
            g.addWidget(t, n // cols, n % cols)
            self.tiles.append((name, t))
        for c in range(cols):
            g.setColumnStretch(c, 1)
        for r in range((len(items) + cols - 1) // cols):
            g.setRowStretch(r, 1)
        self.lay.addLayout(g, 1)
        self.finish()

    def refresh(self):
        for name, t in self.tiles:
            t.live.setText(service_live(name))
