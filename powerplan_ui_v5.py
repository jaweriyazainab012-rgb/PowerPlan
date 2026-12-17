"""
PowerPlan v5 - Smart Load-Shedding Assistant (PyQt5)
Run:  python powerplan_ui_v5.py        (pip install PyQt5)      python powerplan_ui_v5.py --fresh  = ignore saved data

Accounts: jaweria / user123 (User)   tariq / tech123 (Technician)   admin / admin123 (Admin)

NEW IN V5  (cross-check against the proposal; every page the proposal promises now exists)
  * User: Reminders, Favourite areas (+ recently viewed), Profile and settings (change password, preferences)
  * Admin: Areas and feeders, Sorting lab (own page, 4 data shapes), Activity log and backup (save / backup / restore)
  * Data is saved to powerplan_data.json (autosave on logout and close) and can be backed up and restored
  * Salted password hashes, 3 wrong attempts lock the sign-in for 10 seconds
  * Map labels never overlap now, UPS page explains what each turned-off device would cost, merge sort is O(n log n)
  * Sidebar scrolls, so 11 admin pages fit on a 1366x768 laptop

NEW IN V4  (look and feel only, the BACKEND section below is exactly as in v3)
  * New Services home screen: one big tile per service of the signed-in role, with a live status line on each
  * Black and aqua colours in both themes
  * Much larger text on every screen, charts and tables included
  * No icons and no emojis. Plain flat boxes, square corners, monospace numbers
The BACKEND section is plain Python (lists/dicts). Replace each function with YOUR OWN data structure
(hash table, AVL, heap, graph, sorts...) and every screen keeps working. Marked  # DSA:  where they go.
"""
import sys, hashlib, time, random, csv, os, tempfile, json
from datetime import datetime, timedelta
from PyQt5.QtCore import Qt, QRectF, QPointF, QTimer, QTime
from PyQt5.QtGui import QColor, QPainter, QPen, QBrush, QFont, QFontMetrics, QPainterPath, QPixmap, QPolygonF
from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QLabel, QPushButton, QFrame,
    QStackedWidget, QLineEdit, QComboBox, QSlider, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox,
    QDoubleSpinBox, QButtonGroup, QAbstractItemView, QFileDialog, QScrollArea, QAbstractSpinBox, QTimeEdit,
    QSizePolicy, QMessageBox)

FONT = "'Segoe UI','Calibri','Helvetica Neue',Arial,sans-serif"      # used in the stylesheet
MONO = "'Consolas','Menlo','DejaVu Sans Mono','Courier New',monospace"  # times, numbers, tile numbers
FAMILY = "Segoe UI"                                                    # used by the hand-painted charts


def qf(pt, weight=QFont.Normal):
    return QFont(FAMILY, pt, weight)


# ------------------------------------------------------------------ themes (black + aqua)
THEMES = {
    "light": dict(bg="#F0F7F7", surface="#FFFFFF", surface2="#E8F3F3", line="#CBDADA", text="#0A0F10",
                  muted="#566567", primary="#008C8C", primary_d="#006E6E", onp="#FFFFFF", ok="#2B7A3D",
                  warn="#A86400", bad="#B3261E", out="#4A5658", ink="#1B2527", side="#000000"),
    "dark": dict(bg="#050808", surface="#0D1213", surface2="#141B1C", line="#243234", text="#E6F4F3",
                 muted="#8FA3A3", primary="#00E5D4", primary_d="#00BFB0", onp="#000000", ok="#4CAF63",
                 warn="#E3A72F", bad="#EF6B61", out="#6F8082", ink="#C9DCDC", side="#000000"),
}
C = dict(THEMES["dark"])
THEME = ["dark"]


def rgba(h, a):
    c = QColor(h)
    return f"rgba({c.red()},{c.green()},{c.blue()},{a})"


# ============================ BACKEND (sample logic, replace with your own structures) ============================
def mk_hash(pw, salt):
    return hashlib.sha256((salt + pw).encode()).hexdigest()


def new_user(pw, role):
    """(salted hash, role, salt). Never store the password itself."""
    salt = os.urandom(8).hex()
    return (mk_hash(pw, salt), role, salt)


def check_pw(name, pw):
    u = USERS.get(name)
    return bool(u) and u[0] == mk_hash(pw, u[2])


USERS = {"jaweria": new_user("user123", "User"), "tariq": new_user("tech123", "Technician"),
         "admin": new_user("admin123", "Admin")}  # DSA: hash table with chaining
AREAS = {"JT": ("Johar Town", 20, 250), "WT": ("Wapda Town", 300, 0), "MT": ("Model Town", 790, 110),
         "FT": ("Faisal Town", 440, 400), "PS": ("PIA Society", 40, 950), "GB": ("Gulberg", 1000, 520),
         "DH": ("DHA", 880, 950), "LB": ("Liberty", 450, 730)}  # x, y only draw the map (0..1000)
EDGES = [("JT", "WT", 1.6), ("WT", "MT", 1.8), ("JT", "FT", 3), ("JT", "PS", 2.5), ("FT", "PS", 2), ("FT", "MT", 3),
         ("MT", "GB", 3), ("GB", "DH", 6), ("PS", "DH", 5), ("FT", "DH", 4.5), ("PS", "LB", 3.2), ("LB", "DH", 2.8), ("FT", "LB", 2.5)]
OUT = {"JT": [[10, 12], [15, 17]], "WT": [[8, 10], [14, 15]], "MT": [[12, 14], [18, 19]], "FT": [[10, 12], [16, 17]],
       "PS": [[10, 12], [15, 17]], "GB": [[9, 11], [17, 19]], "DH": [[13, 15], [19, 21.5]], "LB": [[11, 13], [20, 22]]}  # DSA: AVL by start time
S = dict(user=None, role=None, area="JT", t=10.5, hist=[], redo=[], log=[], reports={"FT", "PS"}, sent=[],
         inbox=["Reminder: your next outage in Johar Town starts at 15:00. Charge your devices now.", "Welcome to PowerPlan."],
         tix=[["FT", 3], ["MT", 1]], live=None, fav=["JT", "MT"], areahist=[],
         rem=[dict(t=14.5, text="Charge the power bank")],
         settings=dict(auto_remind=True, alerts=True, default_area="JT"),
         tasks=[dict(n="Charge laptop", d=1, u=3, p=1), dict(n="Submit assignment", d=.5, u=3, p=1),
                dict(n="Study notes", d=2, u=2, p=0), dict(n="Iron clothes", d=1 / 3, u=1, p=1)],
         # My Home journal: d = days ago (negative), a/b = hours.  Sample week for Johar Town.
         home=[dict(d=d, a=a, b=b) for d, a, b in [(-1, 10, 12), (-1, 15, 17.25), (-1, 20, 21.5), (-2, 10, 12), (-2, 19.75, 21.25),
               (-3, 10.5, 12), (-3, 15, 17), (-3, 20, 21), (-4, 10, 12), (-4, 15, 16.5), (-5, 10, 12.75), (-5, 20.25, 21.5), (-6, 15, 17)]])
DEVICES = [("Wi-Fi router", 15), ("Laptop", 45), ("LED bulb", 10), ("Fan", 40), ("Fridge", 120)]  # DSA: max-heap by priority


def L(msg):
    S["log"].insert(0, f"{datetime.now():%H:%M}    {msg}")


def hhmm(x):
    m = round(x * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def has_power(k, t):
    return not any(a <= t < b for a, b in OUT[k])


def make_plan(k, tasks):  # DSA: max-heap (urgency), counting/bucket/radix/insertion sorts, queue for leftovers
    P, O, c = [], [], 6
    for a, b in OUT[k]:
        if a > c:
            P.append([c, a])
        O.append([a, b])
        c = b
    if c < 22:
        P.append([c, 22])
    res, wait = [], []
    for tk in sorted(tasks, key=lambda x: -x["u"]):
        W = P if tk["p"] else O
        w = next((w for w in W if w[1] - w[0] >= tk["d"] - 1e-9), None)
        if w:
            res.append((w[0], w[0] + tk["d"], tk))
            w[0] += tk["d"]
        else:
            wait.append(tk)
    return sorted(res, key=lambda r: r[0]), wait


def plan_fit(k, tasks):
    """0-100 score: 60% share of tasks that found a slot + 40% share of HIGH-urgency tasks placed."""
    if not tasks:
        return 100
    plan, wait = make_plan(k, tasks)
    hi = [x for x in tasks if x["u"] == 3]
    hi_ok = sum(1 for _, _, tk in plan if tk["u"] == 3)
    return round(60 * len(plan) / len(tasks) + 40 * (hi_ok / len(hi) if hi else 1))


def dijkstra(src):  # DSA: your own Dijkstra (min-heap)
    d, pv, done = {k: 1e9 for k in AREAS}, {}, set()
    d[src] = 0
    while True:
        u = min((k for k in d if k not in done), key=lambda k: d[k], default=None)
        if u is None or d[u] >= 1e9:
            break
        done.add(u)
        for a, b, w in EDGES:
            v = b if a == u else a if b == u else None
            if v and d[u] + w < d[v]:
                d[v], pv[v] = d[u] + w, u
    return d, pv


def route(s, g):
    d, pv = dijkstra(s)
    p = [g]
    while p[0] != s:
        p.insert(0, pv[p[0]])
    return p, d[g]


def kruskal():  # DSA: your own MST (union-find)
    par = {k: k for k in AREAS}

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    out, tot = set(), 0
    for a, b, w in sorted(EDGES, key=lambda e: e[2]):
        if f(a) != f(b):
            par[f(a)] = f(b)
            out.add(frozenset((a, b)))
            tot += w
    return out, tot


def fault_areas():  # DSA: BFS over neighbouring reports
    seen, bad = set(), set()
    for s in S["reports"]:
        if s in seen:
            continue
        comp, q = [], [s]
        seen.add(s)
        while q:
            u = q.pop(0)
            comp.append(u)
            for a, b, _ in EDGES:
                v = b if a == u else a if b == u else None
                if v and v in S["reports"] and v not in seen:
                    seen.add(v)
                    q.append(v)
        if len(comp) >= 3:
            bad |= set(comp)
    return bad


# ---- My Home journal ----------------------------------------------------------------------------------------
def in_slot(k, t):
    return any(a <= t < b for a, b in OUT[k])


def home_log():
    """Journal in time order.  DSA: AVL / red-black tree keyed by (day, start); in-order walk gives this list,
    and the tree's interval search rejects overlapping entries."""
    return sorted(S["home"], key=lambda e: (e["d"], e["a"]))


def home_overlaps(e):
    return any(x["d"] == e["d"] and e["a"] < x["b"] and e["b"] > x["a"] for x in S["home"])


def home_split(k, e):
    """(scheduled hours, unscheduled hours) of one journal entry, checked quarter-hour by quarter-hour."""
    sch = uns = 0.0
    t = e["a"]
    while t < e["b"] - 1e-9:
        if in_slot(k, t + .01):
            sch += .25
        else:
            uns += .25
        t += .25
    return sch, uns


def home_summary(k):
    """DSA: bucket sort / counting sort. 24 hour-buckets count outage minutes, scheduled vs unscheduled."""
    log = home_log()
    tot, uns_b = [0] * 24, [0] * 24
    sch_h = uns_h = 0.0
    days_hit = {h: set() for h in range(24)}
    for e in log:
        s, u = home_split(k, e)
        sch_h += s
        uns_h += u
        t = e["a"]
        while t < e["b"] - 1e-9:
            h = int(t)
            tot[h] += 15
            if not in_slot(k, t + .01):
                uns_b[h] += 15
                days_hit[h].add(e["d"])
            t += .25
    span = (max(e["d"] for e in log) - min(e["d"] for e in log) + 1) if log else 0
    official = span * sum(b - a for a, b in OUT[k])
    risk = max(range(24), key=lambda h: uns_b[h]) if any(uns_b) else None
    return dict(log=log, tot=tot, uns=uns_b, sch_h=sch_h, uns_h=uns_h, actual=sch_h + uns_h, official=official, span=span,
                risk=risk, risk_days=len(days_hit[risk]) if risk is not None else 0,
                cuts=sum(1 for e in log if home_split(k, e)[1] > .01))


def home_date(d):
    return (datetime.now().date() + timedelta(days=d)).strftime("%a %d %b")


def s_bubble(a):
    a = a[:]
    for i in range(len(a)):
        for j in range(len(a) - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def s_selection(a):
    a = a[:]
    for i in range(len(a)):
        m = min(range(i, len(a)), key=lambda j: a[j])
        a[i], a[m] = a[m], a[i]
    return a


def s_insertion(a):
    a = a[:]
    for i in range(1, len(a)):
        k, j = a[i], i - 1
        while j >= 0 and a[j] > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = k
    return a


def s_merge(a):
    if len(a) < 2:
        return a
    l, r = s_merge(a[:len(a) // 2]), s_merge(a[len(a) // 2:])
    o, i, j = [], 0, 0
    while i < len(l) and j < len(r):
        if l[i] <= r[j]:
            o.append(l[i])
            i += 1
        else:
            o.append(r[j])
            j += 1
    return o + l[i:] + r[j:]


def s_counting(a):
    c = [0] * 1000
    for x in a:
        c[x] += 1
    return [v for v, n in enumerate(c) for _ in range(n)]


def s_radix(a):
    e = 1
    while e < 1000:
        b = [[] for _ in range(10)]
        for x in a:
            b[x // e % 10].append(x)
        a = [x for q in b for x in q]
        e *= 10
    return a


def s_bucket(a):
    b = [[] for _ in range(10)]
    for x in a:
        b[x // 100].append(x)
    return [x for q in b for x in s_insertion(q)]


SORTS = [("Bubble", s_bubble), ("Selection", s_selection), ("Insertion", s_insertion), ("Merge", s_merge),
         ("Counting", s_counting), ("Radix", s_radix), ("Bucket", s_bucket)]
COMPLEXITY = {"Bubble": "O(n^2)", "Selection": "O(n^2)", "Insertion": "O(n^2), O(n) if nearly sorted", "Merge": "O(n log n)",
              "Counting": "O(n + k)", "Radix": "O(d * (n + k))", "Bucket": "O(n + k) on average"}


def area_status(k, t):
    """(has power, short text about what happens next)."""
    if has_power(k, t):
        nx = next((a for a, b in OUT[k] if a > t), None)
        return True, (f"Outage at {hhmm(nx)}" if nx is not None else "No more outages today")
    return False, f"Power back at {hhmm(next(b for a, b in OUT[k] if a <= t < b))}"


def touch_area(k):
    """Recently viewed areas, newest first.  DSA: linked list (move to front)."""
    h = S["areahist"]
    if k in h:
        h.remove(k)
    h.insert(0, k)
    del h[8:]


def all_reminders(k):
    """Manual reminders plus automatic ones 30 min before each outage.  DSA: red-black tree, in-order walk."""
    r = [dict(t=x["t"], text=x["text"], auto=False, ref=x) for x in S["rem"]]
    if S["settings"].get("auto_remind"):
        r += [dict(t=a - .5, text=f"Outage at {hhmm(a)}. Charge your devices", auto=True, ref=None) for a, b in OUT[k] if a - .5 >= 6]
    return sorted(r, key=lambda x: x["t"])


def connected(edges):
    """DFS over the feeder network: is every area still reachable?"""
    adj = {k: [] for k in AREAS}
    for a, b, _ in edges:
        adj[a].append(b)
        adj[b].append(a)
    start = next(iter(AREAS))
    seen, st = {start}, [start]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
    return len(seen) == len(AREAS)


# ---- file storage: one JSON file, one backup file
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(DATA_DIR, "powerplan_data.json")
BACKUP_FILE = os.path.join(DATA_DIR, "powerplan_backup.json")
PERSIST = ("tasks", "home", "inbox", "tix", "sent", "log", "fav", "areahist", "rem", "settings")


def save_state(path=None):
    path = path or STATE_FILE
    try:
        d = {k: S[k] for k in PERSIST}
        d["log"] = S["log"][:500]
        d["reports"] = sorted(S["reports"])
        d["users"] = {n: list(v) for n, v in USERS.items()}
        d["out"] = OUT
        d["edges"] = [list(e) for e in EDGES]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
        return True
    except OSError:
        return False


def load_state(path=None):
    """Returns True when a valid file was loaded. A broken file is ignored, the demo data stays."""
    path = path or STATE_FILE
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        users = {n: tuple(v) for n, v in d["users"].items()}
        out = {k: [list(x) for x in v] for k, v in d["out"].items()}
        edges = [(a, b, float(w)) for a, b, w in d["edges"]]
        if set(out) != set(AREAS) or not users or any(len(v) != 3 for v in users.values()):
            return False
        for k in PERSIST:
            if k in d:
                S[k] = d[k]
        S["reports"] = set(d.get("reports", []))
        USERS.clear()
        USERS.update(users)
        OUT.clear()
        OUT.update(out)
        EDGES[:] = edges
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def file_time(path):
    try:
        return datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d %b %H:%M")
    except OSError:
        return None


# ============================ UI helpers ============================
def lab(text="", name=None, wrap=False):
    q = QLabel(text)
    if name:
        q.setObjectName(name)
    q.setWordWrap(wrap)
    return q


def btn(text, kind="primary"):
    b = QPushButton(text)
    b.setObjectName(kind)
    b.setCursor(Qt.PointingHandCursor)
    return b


def pill(text, kind="neutral"):
    q = QLabel(text)
    q.setObjectName("pill")
    q.setProperty("kind", kind)
    q.setAlignment(Qt.AlignCenter)
    q.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
    q.setFixedHeight(30)
    q.setMinimumWidth(QFontMetrics(qf(11, QFont.Bold)).horizontalAdvance(text) + 42)
    return q


def cellw(w, align=Qt.AlignLeft):
    box = QWidget()
    l = QHBoxLayout(box)
    l.setContentsMargins(6, 0, 6, 0)
    if align == Qt.AlignLeft:
        l.addWidget(w)
        l.addStretch()
    else:
        l.addStretch()
        l.addWidget(w)
    return box


def card(title=None, sub=None):
    f = QFrame()
    f.setObjectName("card")
    l = QVBoxLayout(f)
    l.setContentsMargins(24, 20, 24, 22)
    l.setSpacing(14)
    f.actions = QHBoxLayout()
    f.actions.setSpacing(8)
    if title:
        top = QHBoxLayout()
        tl = QVBoxLayout()
        tl.setSpacing(2)
        tl.addWidget(lab(title, "ct"))
        if sub:
            tl.addWidget(lab(sub, "csub"))
        top.addLayout(tl)
        top.addStretch()
        top.addLayout(f.actions)
        l.addLayout(top)
    return f, l


class Stat(QFrame):
    """KPI box: coloured bar on the left, label, big monospace value, note. `key` is a colour name from C."""
    def __init__(self, title, key):
        super().__init__()
        self.setObjectName("card")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.key = key
        col = QVBoxLayout(self)
        col.setContentsMargins(28, 16, 18, 16)
        col.setSpacing(0)
        self.title, self.val, self.note = lab(title, "statt"), lab("", "statv"), lab("", "statn")
        for w in (self.title, self.val, self.note):
            col.addWidget(w)
        self.setMinimumWidth(215)

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 6, 6)
        p.setClipPath(clip)
        p.fillRect(QRectF(0, 0, 8, self.height()), QColor(C[self.key]))


class Alert(QFrame):
    """Flat message bar with a thick coloured left edge. kind: info / ok / warn / danger."""
    def __init__(self, closable=True):
        super().__init__()
        self.setObjectName("alert")
        self.hide()
        l = QHBoxLayout(self)
        l.setContentsMargins(20, 14, 12, 14)
        l.setSpacing(12)
        self.tx = QLabel()
        self.tx.setObjectName("alerttx")
        self.tx.setWordWrap(True)
        l.addWidget(self.tx, 1)
        x = QPushButton("Dismiss")
        x.setObjectName("linkbtn")
        x.setCursor(Qt.PointingHandCursor)
        x.clicked.connect(self.hide)
        x.setVisible(closable)
        l.addWidget(x)

    def text(self):
        return self.tx.text()

    def show_msg(self, text, kind="info"):
        self.setProperty("kind", kind)
        self.style().unpolish(self)
        self.style().polish(self)
        self.tx.setText(text)
        self.show()


class ListBox(QWidget):
    """Plain list rows: coloured edge, text, optional tag. Rows are (text, colour name or None, tag or None)."""
    def __init__(self):
        super().__init__()
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(0, 0, 0, 0)
        self.v.setSpacing(0)

    def set(self, rows, empty="Nothing here yet."):
        while self.v.count():
            w = self.v.takeAt(0).widget()
            if w:
                w.setParent(None)
                w.deleteLater()
        for r in rows or [(empty, None, None)]:
            text, color, tag = r
            row = QFrame()
            row.setObjectName("row")
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 12, 0, 12)
            h.setSpacing(14)
            if color:
                bar = QFrame()
                bar.setFixedSize(5, 28)
                bar.setStyleSheet(f"background:{C[color]};border:none;")
                h.addWidget(bar, 0, Qt.AlignVCenter)
            t = lab(text, "rowt", True)
            h.addWidget(t, 1)
            if tag:
                h.addWidget(pill(*tag))
            self.v.addWidget(row)


HEAD_H = 46


def table(cols):
    t = QTableWidget(0, len(cols))
    t.setHorizontalHeaderLabels([c.upper() for c in cols])
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setShowGrid(False)
    t.setWordWrap(False)
    t.setFocusPolicy(Qt.NoFocus)
    t.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    t.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    t.horizontalHeader().setHighlightSections(False)
    t.horizontalHeader().setFixedHeight(HEAD_H)
    return t


def fill(t, rows, rh=56, empty="No data"):
    rh = max(rh, 56)
    for r in range(t.rowCount()):
        for c in range(t.columnCount()):
            old = t.cellWidget(r, c)
            if old:
                old.hide()
                t.removeCellWidget(r, c)
    t.clearContents()
    t.setRowCount(len(rows))
    for r, row in enumerate(rows):
        t.setRowHeight(r, rh)
        for c, v in enumerate(row):
            if isinstance(v, QWidget):
                t.setCellWidget(r, c, v)
            else:
                t.setItem(r, c, QTableWidgetItem(str(v)))
    t.setFixedHeight(HEAD_H + max(rh * len(rows), 64) + 4)
    t.setProperty("empty", not rows)


class Ring(QWidget):
    """Circular progress with centre text."""
    def __init__(self, size=150):
        super().__init__()
        self.v, self.col, self.big, self.small = 0.0, "primary", "", ""
        self.setFixedSize(size, size)

    def set(self, v, col, big, small=""):
        self.v, self.col, self.big, self.small = max(0, min(1, v)), col, big, small
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        pw = max(9, self.width() * .09)
        r = QRectF(pw + 1, pw + 1, self.width() - 2 * pw - 2, self.height() - 2 * pw - 2)
        p.setPen(QPen(QColor(C["line"]), pw, Qt.SolidLine, Qt.FlatCap))
        p.drawArc(r, 0, 360 * 16)
        if self.v > 0:
            p.setPen(QPen(QColor(C[self.col]), pw, Qt.SolidLine, Qt.FlatCap))
            p.drawArc(r, 90 * 16, int(-self.v * 360 * 16))
        p.setPen(QColor(C["text"]))
        fs = max(14, int(self.width() * .15))
        while fs > 9 and QFontMetrics(QFont("Consolas", fs, QFont.Bold)).horizontalAdvance(self.big) > self.width() * .58:
            fs -= 1
        p.setFont(QFont("Consolas", fs, QFont.Bold))
        p.drawText(QRectF(0, self.height() / 2 - fs * 1.5, self.width(), fs * 1.8), Qt.AlignCenter, self.big)
        p.setPen(QColor(C["muted"]))
        sp = max(10, int(self.width() * .07))
        while sp > 8 and QFontMetrics(qf(sp)).horizontalAdvance(self.small) > self.width() * .56:
            sp -= 1
        p.setFont(qf(sp))
        p.drawText(QRectF(0, self.height() / 2 + fs * .45, self.width(), 24), Qt.AlignCenter, self.small)


class BarChart(QWidget):
    """Horizontal bars: rows of (label, value, text)."""
    ROW = 48

    def __init__(self):
        super().__init__()
        self.rows, self.hot = [], True

    def set(self, rows):
        self.rows = rows
        self.setMinimumHeight(max(70, self.ROW * len(rows) + 10))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.rows:
            return
        mx, lw = max(v for _, v, _ in self.rows) or 1, 170
        for i, (name, v, txt) in enumerate(self.rows):
            y = 4 + i * self.ROW
            p.setPen(QColor(C["text"]))
            p.setFont(qf(12))
            p.drawText(QRectF(0, y, lw - 10, 32), Qt.AlignVCenter | Qt.AlignLeft, name)
            full = self.width() - lw - 100
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(C["line"]))
            p.drawRoundedRect(QRectF(lw, y + 6, full, 20), 3, 3)
            p.setBrush(QColor(C["primary"] if (i or not self.hot) else C["bad"]))
            p.drawRoundedRect(QRectF(lw, y + 6, max(10, full * v / mx), 20), 3, 3)
            p.setPen(QColor(C["text"]))
            p.setFont(QFont("Consolas", 12, QFont.Bold))
            p.drawText(QRectF(lw + full + 10, y, 90, 32), Qt.AlignVCenter | Qt.AlignLeft, txt)


class HourStrip(QWidget):
    """24 hour-buckets. Grey = outage minutes in that hour, red = minutes that were NOT in the official timetable."""
    def __init__(self):
        super().__init__()
        self.tot, self.uns, self.risk = [0] * 24, [0] * 24, None
        self.setMinimumHeight(180)

    def set(self, tot, uns, risk):
        self.tot, self.uns, self.risk = tot, uns, risk
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        gap, w, H = 5, self.width(), 96
        cw = (w - gap * 23) / 24
        mx = max(self.tot + [1])
        for h in range(24):
            x = h * (cw + gap)
            cell = QRectF(x, 8, cw, H)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(C["surface2"]))
            p.drawRect(cell)
            if self.tot[h]:
                hh = H * self.tot[h] / mx
                col = QColor(C["out"])
                col.setAlpha(170)
                p.setBrush(col)
                p.drawRect(QRectF(x, 8 + H - hh, cw, hh))
            if self.uns[h]:
                uh = H * self.uns[h] / mx
                p.setBrush(QColor(C["bad"]))
                p.drawRect(QRectF(x, 8 + H - uh, cw, uh))
            if h == self.risk:
                p.setPen(QPen(QColor(C["primary"]), 3))
                p.setBrush(Qt.NoBrush)
                p.drawRect(cell.adjusted(-2, -2, 2, 2))
            if h % 3 == 0:
                p.setPen(QColor(C["muted"]))
                p.setFont(QFont("Consolas", 11, QFont.Bold))
                p.drawText(QRectF(x - 16, H + 14, cw + 32, 22), Qt.AlignCenter, f"{h:02d}")
        lx, ly = 0, H + 52
        p.setFont(qf(11))
        for col, txt in ((QColor(C["out"]), "Outage minutes"), (QColor(C["bad"]), "Outside the official timetable"),
                         (QColor(C["primary"]), "Highest-risk hour")):
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRect(QRectF(lx, ly + 4, 14, 14))
            p.setPen(QColor(C["text"]))
            fm = QFontMetrics(p.font())
            p.drawText(QRectF(lx + 22, ly, 320, 22), Qt.AlignVCenter, txt)
            lx += 22 + fm.horizontalAdvance(txt) + 30


class Timeline(QWidget):
    """Day timeline: power lane (green) with outage blocks, plus the planned tasks."""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(370)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        x = lambda t: 8 + (w - 16) * (t - 6) / 16
        top, bh = 60, 50
        p.setFont(QFont("Consolas", 11, QFont.Bold))
        for h in range(6, 23, 2):
            p.setPen(QPen(QColor(C["line"]), 1, Qt.DashLine))
            p.drawLine(QPointF(x(h), top - 6), QPointF(x(h), self.height() - 44))
            p.setPen(QColor(C["muted"]))
            al = Qt.AlignLeft if h == 6 else Qt.AlignRight if h == 22 else Qt.AlignCenter
            lx0 = x(h) if h == 6 else x(h) - 64 if h == 22 else x(h) - 32
            p.drawText(QRectF(lx0, 0, 64, 22), al | Qt.AlignVCenter, f"{h:02d}:00")
        bar = QRectF(8, top, w - 16, bh)
        clip = QPainterPath()
        clip.addRoundedRect(bar, 4, 4)
        p.save()
        p.setClipPath(clip)
        p.fillRect(bar, QColor(C["ok"]))
        p.setFont(qf(12, QFont.DemiBold))
        for a, b in OUT[S["area"]]:
            r = QRectF(x(a), top, x(b) - x(a), bh)
            p.fillRect(r, QColor(C["out"]))
            p.fillRect(r, QBrush(QColor(255, 255, 255, 40), Qt.BDiagPattern))
            lbl = f"Outage  {hhmm(a)} - {hhmm(b)}"
            if r.width() > QFontMetrics(p.font()).horizontalAdvance(lbl) + 18:
                p.setPen(QColor("white"))
                p.drawText(r, Qt.AlignCenter, lbl)
            elif r.width() > 74:
                p.setPen(QColor("white"))
                p.drawText(r, Qt.AlignCenter, "Outage")
        p.restore()
        plan, _ = make_plan(S["area"], S["tasks"])
        fm = QFontMetrics(qf(12, QFont.DemiBold))
        ends, chips = [], []
        for a, b, tk in plan:
            col = QColor(C["primary"] if tk["p"] else C["ink"])
            blk = QRectF(x(a), top + bh + 12, max(8, x(b) - x(a)), 10)
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRect(blk)
            text = f"{tk['n']}  {hhmm(a)}"
            lw = fm.horizontalAdvance(text) + 42
            lx = min(max(blk.left(), 8), w - 8 - lw)
            row = next((i for i, e in enumerate(ends) if lx > e + 8), None)
            if row is None:
                ends.append(0)
                row = len(ends) - 1
            ends[row] = lx + lw
            ly = top + bh + 34 + row * 48
            cx = min(max(blk.center().x(), lx + 14), lx + lw - 14)
            p.setPen(QPen(col, 2))
            p.drawLine(QPointF(blk.center().x(), blk.bottom()), QPointF(cx, ly))
            chips.append((lx, ly, lw, col, text))
        for lx, ly, lw, col, text in chips:
            pill_r = QRectF(lx, ly, lw, 38)
            p.setBrush(QColor(C["surface"]))
            p.setPen(QPen(QColor(C["muted"]), 1.5))
            p.drawRoundedRect(pill_r, 4, 4)
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRect(QRectF(lx + 10, ly + 12, 14, 14))
            p.setPen(QColor(C["text"]))
            p.setFont(qf(12, QFont.DemiBold))
            p.drawText(QRectF(lx + 32, ly, lw - 34, 38), Qt.AlignVCenter | Qt.AlignLeft, text)
        nx = x(S["t"])
        p.setPen(QPen(QColor(C["text"]), 3))
        p.drawLine(QPointF(nx, top - 10), QPointF(nx, top + bh + 8))
        chip = QRectF(nx - 32, top - 36, 64, 26)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(C["text"]))
        p.drawRoundedRect(chip, 4, 4)
        p.setPen(QColor(C["surface"]))
        p.setFont(QFont("Consolas", 11, QFont.Bold))
        p.drawText(chip, Qt.AlignCenter, hhmm(S["t"]))
        ly, lx = self.height() - 18, 8
        p.setFont(qf(11))
        for col, txt in ((C["ok"], "Power"), (C["out"], "Outage"), (C["primary"], "Task that needs power"), (C["ink"], "Task for the outage")):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(col))
            p.drawRect(QRectF(lx, ly - 7, 14, 14))
            p.setPen(QColor(C["text"]))
            p.drawText(QRectF(lx + 22, ly - 12, 260, 24), Qt.AlignVCenter, txt)
            lx += 22 + QFontMetrics(p.font()).horizontalAdvance(txt) + 30


class GraphView(QWidget):
    """Map of areas. Green node = power now, grey = outage now. Used for nearest power, faults, routes and cables."""
    def __init__(self, on_click=None):
        super().__init__()
        self.setMinimumHeight(600)
        self.hl, self.hn, self.bad, self.on_click = set(), set(), set(), on_click
        if on_click:
            self.setCursor(Qt.PointingHandCursor)

    def pos(self, k):
        nx, ny = AREAS[k][1] / 1000, AREAS[k][2] / 1000
        return QPointF(80 + nx * (self.width() - 160), 62 + ny * (self.height() - 200))

    def label_rects(self):
        """One 68x26 label per feeder. Try several spots along the cable and take the first that touches no node,
        no area name and no other label."""
        fm = QFontMetrics(qf(12, QFont.DemiBold))
        blocked = []
        for k in AREAS:
            c = self.pos(k)
            tw = fm.horizontalAdvance(AREAS[k][0]) + 14
            blocked += [QRectF(c.x() - 34, c.y() - 34, 68, 68), QRectF(c.x() - tw / 2, c.y() + 36, tw, 26)]
        out = {}
        for a, b, w in EDGES:
            pa, pb = self.pos(a), self.pos(b)
            d = pb - pa
            ln = max(1.0, (d.x() ** 2 + d.y() ** 2) ** .5)
            nrm = QPointF(-d.y() / ln, d.x() / ln)  # unit normal, lets a label sit beside its cable
            best, best_hit = None, 1e9
            for off in (0, 20, -20, 34, -34):
                for fr in (.5, .4, .6, .3, .7, .22, .78, .15, .85, .1, .9):
                    m = pa + d * fr + nrm * off
                    r = QRectF(m.x() - 34, m.y() - 13, 68, 26)
                    hit = sum(1 for x in blocked if x.intersects(r))
                    if hit < best_hit:
                        best, best_hit = r, hit
                    if not hit:
                        break
                if not best_hit:
                    break
            blocked.append(best)
            out[(a, b)] = best
        return out

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(C["line"]))
        for gx in range(14, self.width(), 28):
            for gy in range(14, self.height(), 28):
                p.drawRect(QRectF(gx, gy, 2, 2))
        for a, b, w in EDGES:
            on = frozenset((a, b)) in self.hl
            p.setPen(QPen(QColor(C["primary"] if on else C["muted"]), 6 if on else 2.5, Qt.SolidLine, Qt.FlatCap))
            p.drawLine(self.pos(a), self.pos(b))
        p.setFont(qf(11, QFont.DemiBold))
        rects = self.label_rects()
        for a, b, w in EDGES:
            r = rects[(a, b)]
            p.setPen(QPen(QColor(C["muted"]), 1))
            p.setBrush(QColor(C["surface"]))
            p.drawRoundedRect(r, 4, 4)
            p.setPen(QColor(C["text"]))
            p.drawText(r, Qt.AlignCenter, f"{w:g} km")
        for k in AREAS:
            c, on = self.pos(k), has_power(k, S["t"])
            if k in self.bad:
                halo = QColor(C["bad"])
                halo.setAlpha(55)
                p.setPen(Qt.NoPen)
                p.setBrush(halo)
                p.drawEllipse(c, 46, 46)
            ring = C["bad"] if k in self.bad else C["primary"] if k in self.hn else C["surface"]
            p.setPen(QPen(QColor(ring), 5 if (k in self.bad or k in self.hn) else 3))
            p.setBrush(QColor(C["ok"] if on else C["out"]))
            p.drawEllipse(c, 29, 29)
            p.setPen(QColor("white"))
            p.setFont(qf(13, QFont.Bold))
            p.drawText(QRectF(c.x() - 29, c.y() - 29, 58, 58), Qt.AlignCenter, k)
            p.setFont(qf(12, QFont.DemiBold))
            tw = QFontMetrics(p.font()).horizontalAdvance(AREAS[k][0]) + 14
            nr = QRectF(c.x() - tw / 2, c.y() + 36, tw, 26)
            bgc = QColor(C["bg"])
            bgc.setAlpha(235)
            p.setPen(Qt.NoPen)
            p.setBrush(bgc)
            p.drawRect(nr)
            p.setPen(QColor(C["text"]))
            p.drawText(nr, Qt.AlignCenter, AREAS[k][0])
        p.setFont(qf(11))
        fm = QFontMetrics(p.font())
        items = ((C["ok"], "Has power"), (C["out"], "Outage"), (C["bad"], "Reported or fault"), (C["primary"], "Route"))
        widths = [36 + fm.horizontalAdvance(t) + 18 for _, t in items]
        two = sum(widths) > self.width() - 32
        lx, ly = 16, self.height() - (58 if two else 34)
        for i, ((col, txt), wd) in enumerate(zip(items, widths)):
            if two and i == 2:
                lx, ly = 16, ly + 26
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(col))
            p.drawEllipse(QPointF(lx + 7, ly + 11), 7, 7)
            p.setPen(QColor(C["text"]))
            p.drawText(QRectF(lx + 22, ly, 220, 22), Qt.AlignVCenter, txt)
            lx += wd

    def mousePressEvent(self, e):
        if self.on_click:
            for k in AREAS:
                if (self.pos(k) - e.pos()).manhattanLength() < 56:
                    self.on_click(k)
                    return


# ============================ stylesheet ============================
ASSETS = tempfile.gettempdir()


def build_assets():
    def save(name, color, pts, w=2.2):
        pm = QPixmap(32, 32)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(color), w * 2, Qt.SolidLine, Qt.SquareCap, Qt.MiterJoin))
        p.drawPolyline(QPolygonF([QPointF(a * 32, b * 32) for a, b in pts]))
        p.end()
        path = os.path.join(ASSETS, name)
        pm.save(path, "PNG")
        return path.replace("\\", "/")
    return (save(f"pp_chev_{THEME[0]}.png", C["muted"], [(.25, .38), (.5, .64), (.75, .38)]),
            save(f"pp_check_{THEME[0]}.png", C["onp"], [(.22, .52), (.43, .72), (.78, .3)], 2.6))


def build_style():
    chev, chk = build_assets()
    c = C
    pl = "border-radius:3px;padding:3px 12px;font-size:14px;font-weight:700;"
    return f"""
QWidget{{font-family:{FONT};font-size:16px;color:{c['text']};}}
#root,#content{{background:{c['bg']};}} #inner{{background:transparent;}}
QScrollArea{{background:transparent;border:none;}}
QScrollBar:vertical{{background:transparent;width:14px;margin:4px 2px;}}
QScrollBar::handle:vertical{{background:{c['line']};border-radius:3px;min-height:40px;}} QScrollBar::handle:vertical:hover{{background:{c['muted']};}}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}} QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{{background:transparent;}}
QToolTip{{background:{c['text']};color:{c['surface']};border:none;padding:6px 8px;font-size:14px;}}
#side{{background:{c['side']};}} #side QLabel{{background:transparent;}}
#brand{{color:white;font-size:28px;font-weight:700;}} #brandbar{{background:{c['primary']};}} #brandsub{{color:#A8B8B8;font-size:14px;}}
#navsec{{color:#7F9090;font-size:13px;font-weight:700;padding:0 14px;}}
#nav{{background:transparent;color:#D5E3E3;border:none;border-radius:4px;padding:11px 14px;text-align:left;font-size:17px;font-weight:500;}}
#nav:hover{{background:rgba(255,255,255,0.08);color:white;}}
#nav:checked{{background:{c['primary']};color:{c['onp']};font-weight:700;}}
#sideuser{{background:rgba(255,255,255,0.07);border-radius:6px;}} #sideuser QLabel{{background:transparent;}}
#sideuser #avatar{{background:{c['primary']};color:{c['onp']};font-weight:700;font-size:18px;border-radius:4px;}}
#sidename{{color:white;font-weight:700;font-size:16px;}} #siderole{{color:#A8B8B8;font-size:14px;}}
#logout{{background:transparent;color:#D5E3E3;border:1px solid rgba(255,255,255,0.28);border-radius:4px;padding:7px 12px;font-size:14px;font-weight:600;}}
#logout:hover{{background:rgba(255,255,255,0.12);color:white;}}
#top{{background:{c['surface']};border-bottom:2px solid {c['line']};}}
#topl{{color:{c['muted']};font-size:15px;font-weight:600;}}
#h1{{font-size:34px;font-weight:700;}} #sub{{color:{c['muted']};font-size:17px;}}
#ct{{font-size:21px;font-weight:700;}} #csub{{color:{c['muted']};font-size:15px;}}
#card{{background:{c['surface']};border:1px solid {c['line']};border-radius:6px;}}
#card QLabel{{background:transparent;}}
#statt{{color:{c['muted']};font-size:15px;font-weight:600;}} #statv{{font-family:{MONO};font-size:34px;font-weight:700;}} #statn{{color:{c['muted']};font-size:14px;}}
#rowt{{font-size:16px;}} #row{{border:none;border-bottom:1px solid {c['line']};background:transparent;}}
#hint{{color:{c['muted']};font-size:15px;}}
#pill{{{pl}}}
#pill[kind="neutral"]{{background:{rgba(c['muted'], .18)};color:{c['text']};{pl}}}
#pill[kind="ok"]{{background:{rgba(c['ok'], .18)};color:{c['ok']};{pl}}}
#pill[kind="warn"]{{background:{rgba(c['warn'], .20)};color:{c['warn']};{pl}}}
#pill[kind="bad"]{{background:{rgba(c['bad'], .18)};color:{c['bad']};{pl}}}
#pill[kind="info"]{{background:{rgba(c['primary'], .16)};color:{c['primary']};{pl}}}
#pill[kind="out"]{{background:{rgba(c['out'], .22)};color:{c['text']};{pl}}}
#alert{{border-radius:4px;background:{c['surface']};border:1px solid {c['line']};}}
#alert[kind="info"]{{background:{rgba(c['primary'], .09)};border:1px solid {rgba(c['primary'], .40)};border-left:6px solid {c['primary']};}}
#alert[kind="ok"]{{background:{rgba(c['ok'], .09)};border:1px solid {rgba(c['ok'], .40)};border-left:6px solid {c['ok']};}}
#alert[kind="warn"]{{background:{rgba(c['warn'], .11)};border:1px solid {rgba(c['warn'], .50)};border-left:6px solid {c['warn']};}}
#alert[kind="danger"]{{background:{rgba(c['bad'], .10)};border:1px solid {rgba(c['bad'], .45)};border-left:6px solid {c['bad']};}}
#alert QLabel{{background:transparent;}} #alerttx{{font-weight:600;font-size:16px;}}
#primary{{background:{c['primary']};color:{c['onp']};border:none;border-bottom:3px solid {c['primary_d']};border-radius:4px;padding:11px 22px 9px 22px;font-size:16px;font-weight:700;}}
#primary:hover{{background:{c['primary_d']};}} #primary:disabled{{background:{c['line']};color:{c['muted']};border-bottom:3px solid {c['line']};}}
#ghost{{background:{c['surface']};color:{c['text']};border:1px solid {c['muted']};border-radius:4px;padding:9px 16px;font-weight:600;font-size:15px;}}
#ghost:hover{{background:{c['surface2']};border-color:{c['text']};}}
#dghost{{background:transparent;color:{c['bad']};border:1px solid {c['bad']};border-radius:4px;padding:7px 14px;font-weight:600;font-size:15px;}}
#dghost:hover{{background:{rgba(c['bad'], .12)};}}
#linkbtn{{background:transparent;color:{c['muted']};border:none;font-size:14px;font-weight:600;padding:4px 8px;text-decoration:underline;}}
#linkbtn:hover{{color:{c['text']};}}
#tbtn{{background:{c['surface']};color:{c['text']};border:1px solid {c['muted']};border-radius:4px;padding:8px 14px;font-size:15px;font-weight:600;}}
#tbtn:hover{{background:{c['surface2']};border-color:{c['text']};}}
#okbtn{{background:{c['ok']};color:{c['onp']};border:none;border-bottom:3px solid {rgba(c['ok'], .6)};border-radius:4px;padding:11px 22px 9px 22px;font-size:16px;font-weight:700;}}
#okbtn:hover{{background:{rgba(c['ok'], .85)};}}
#timechip{{background:{c['surface2']};border:1px solid {c['muted']};border-radius:4px;padding:6px 12px;font-family:{MONO};font-size:18px;font-weight:700;}}
#loginright{{background:{c['surface']};}} #loginright QLabel{{background:transparent;}}
#loginbrand{{background:{c['side']};border-right:10px solid {c['primary']};}}
#tile{{background:{c['surface']};border:2px solid {c['line']};border-left:10px solid {c['primary']};border-radius:6px;}}
#tile:hover{{background:{c['surface2']};border:2px solid {c['primary']};border-left:10px solid {c['primary_d']};}}
#tile QLabel{{background:transparent;}}
#tnum{{font-family:{MONO};font-size:18px;font-weight:700;color:{c['muted']};}}
#topen{{font-size:14px;font-weight:700;color:{c['muted']};}}
#tname{{font-size:30px;font-weight:700;}}
#tdesc{{font-size:17px;color:{c['muted']};}}
#tlive{{font-family:{MONO};font-size:17px;font-weight:700;color:{c['primary']};}}
QLineEdit,QComboBox,QDoubleSpinBox,QTimeEdit{{background:{c['surface']};border:1px solid {rgba(c['muted'], .75)};border-radius:4px;padding:10px 12px;font-size:16px;selection-background-color:{c['primary']};selection-color:{c['onp']};}}
QLineEdit:focus,QComboBox:focus,QDoubleSpinBox:focus,QTimeEdit:focus{{border:2px solid {c['primary']};padding:9px 11px;}}
QComboBox{{padding-right:34px;}} QComboBox::drop-down{{border:none;width:30px;subcontrol-origin:padding;subcontrol-position:center right;}}
QComboBox::down-arrow{{image:url({chev});width:14px;height:14px;}}
QComboBox QAbstractItemView{{background:{c['surface']};border:1px solid {c['muted']};selection-background-color:{rgba(c['primary'], .20)};selection-color:{c['text']};outline:0;padding:4px;font-size:16px;}}
QSlider::groove:horizontal{{height:6px;background:{c['line']};border-radius:1px;}}
QSlider::sub-page:horizontal{{background:{c['primary']};border-radius:1px;}}
QSlider::handle:horizontal{{background:{c['text']};border:none;width:12px;height:22px;margin:-8px 0;border-radius:2px;}}
QCheckBox{{spacing:10px;font-size:16px;}} QCheckBox::indicator{{width:22px;height:22px;border-radius:3px;border:2px solid {c['muted']};background:{c['surface']};}}
QCheckBox::indicator:checked{{background:{c['primary']};border-color:{c['primary']};image:url({chk});}}
QTableWidget{{background:transparent;border:none;outline:none;font-size:16px;selection-background-color:{rgba(c['primary'], .10)};selection-color:{c['text']};}}
QTableWidget::item{{padding:0 12px;border-bottom:1px solid {c['line']};}}
QHeaderView{{background:transparent;}} QHeaderView::section{{background:transparent;color:{c['muted']};border:none;border-bottom:2px solid {c['line']};padding:0 12px;font-size:13px;font-weight:700;}}
"""


# ============================ pages ============================
P0 = THEMES["light"]


class Page(QScrollArea):
    def __init__(self, title, sub):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        inner.setObjectName("inner")
        self.setWidget(inner)
        self.lay = QVBoxLayout(inner)
        self.lay.setContentsMargins(36, 30, 36, 36)
        self.lay.setSpacing(22)
        head = QHBoxLayout()
        tl = QVBoxLayout()
        tl.setSpacing(2)
        tl.addWidget(lab(title, "h1"))
        tl.addWidget(lab(sub, "sub"))
        head.addLayout(tl)
        head.addStretch()
        self.actions = QHBoxLayout()
        self.actions.setSpacing(10)
        head.addLayout(self.actions)
        self.lay.addLayout(head)
        self.note = Alert()

    def msg(self, text, bad=False, kind=None):
        self.note.show_msg(text, kind or ("danger" if bad else "info"))

    def add_note(self):
        self.lay.addWidget(self.note)

    def finish(self):
        self.lay.addStretch()

    def refresh(self):
        pass


def hrow(*items, gap=16):
    r = QHBoxLayout()
    r.setSpacing(gap)
    for it in items:
        w, s = it if isinstance(it, tuple) else (it, 1)
        (r.addLayout if isinstance(w, QHBoxLayout) or isinstance(w, QVBoxLayout) else r.addWidget)(w, s)
    return r


def field(label, widget):
    v = QVBoxLayout()
    v.setSpacing(5)
    v.addWidget(lab(label, "hint"))
    v.addWidget(widget)
    return v


def sev_pill(n):
    return pill({3: "Critical", 2: "High", 1: "Low"}.get(n, str(n)), {3: "bad", 2: "warn", 1: "neutral"}.get(n, "neutral"))


def spin(lo, hi, val, step=.25, suffix=""):
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setSingleStep(step)
    s.setValue(val)
    s.setSuffix(suffix)
    s.setButtonSymbols(QAbstractSpinBox.NoButtons)
    return s


# ---------------------------------------------------------------- USER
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
        self.hrs = spin(.25, 8, 1, .25, " h")
        self.urg = QComboBox()
        self.urg.addItems(["High", "Medium", "Low"])
        self.pw = QCheckBox("Needs electricity")
        self.pw.setChecked(True)
        add = btn("Add to my plan", "primary")
        add.clicked.connect(self.add)
        al.addLayout(field("Task name", self.name))
        al.addLayout(hrow(field("Time needed", self.hrs), field("Urgency", self.urg)))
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
        S["hist"].append([dict(x) for x in S["tasks"]])
        S["redo"].clear()
        S["tasks"].append(dict(n=n, d=self.hrs.value(), u=3 - self.urg.currentIndex(), p=int(self.pw.isChecked())))
        self.name.clear()
        L("Task added: " + n)
        self.msg(f"Task added: {n}. Your plan has been rebuilt.", kind="ok")
        self.app.refresh()

    def undo(self):
        if not S["hist"]:
            return self.msg("Nothing to undo.", True)
        S["redo"].append([dict(x) for x in S["tasks"]])
        S["tasks"] = S["hist"].pop()
        self.msg("Last change undone.", kind="info")
        self.app.refresh()

    def redo(self):
        if not S["redo"]:
            return self.msg("Nothing to redo.", True)
        S["hist"].append([dict(x) for x in S["tasks"]])
        S["tasks"] = S["redo"].pop()
        self.msg("Change restored.", kind="info")
        self.app.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save plan", "powerplan_today.csv", "CSV (*.csv)")
        if path:
            self.write_csv(path)

    def write_csv(self, path):
        with open(path, "w", newline="") as f:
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
        self.tl.update()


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
        for n, w in DEVICES:
            keep = (tot + w) * h <= b
            if not keep:
                off.append((n, w, tot))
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


class Near(Page):
    def __init__(self, app):
        super().__init__("Nearest power", "No electricity? Find the closest area that has it")
        self.add_note()
        f, l = card("Area map", "Distances in km along the feeder network")
        self.g = GraphView()
        l.addWidget(self.g)
        rf, rl = card("Your route")
        rf.setFixedWidth(360)
        self.steps = ListBox()
        rl.addWidget(self.steps)
        rl.addStretch()
        self.lay.addLayout(hrow((f, 1), (rf, 0), gap=18))
        self.finish()

    def refresh(self):
        s, t = S["area"], S["t"]
        self.g.hl, self.g.hn = set(), {s}
        if has_power(s, t):
            self.msg(f"{AREAS[s][0]} has power at {hhmm(t)}. You can stay here.", kind="ok")
            self.steps.set([("You already have electricity. No trip needed.", "ok", None)])
        else:
            d, _ = dijkstra(s)
            c = [k for k in AREAS if k != s and has_power(k, t)]
            if not c:
                self.msg("No area has power right now.", True)
                self.steps.set([("No area has power right now.", "bad", None)])
            else:
                b = min(c, key=lambda k: d[k])
                p, km = route(s, b)
                self.g.hl = {frozenset((p[i - 1], p[i])) for i in range(1, len(p))}
                self.g.hn = set(p)
                self.msg(f"Nearest power: {AREAS[b][0]}, {km:.1f} km away", kind="warn")
                self.steps.set([(AREAS[k][0], "primary",
                                 ("Start", "neutral") if i == 0 else (f"{km:.1f} km", "ok") if i == len(p) - 1 else None) for i, k in enumerate(p)])
        self.g.update()


class Report(Page):
    def __init__(self, app):
        super().__init__("Report outage", "Tell us when your area has no power. Connected reports reveal feeder faults")
        self.app = app
        hf, hl = card()
        hl.setSpacing(14)
        hl.addWidget(lab("No electricity at your place?", "ct"))
        hl.addWidget(lab("Your report is added to the area counter. When three connected areas report no power, PowerPlan "
                         "flags a feeder fault and sends technicians.", "sub", True))
        b = btn("Report no power in my area", "primary")
        b.clicked.connect(self.go)
        hl.addWidget(b, 0, Qt.AlignLeft)
        self.add_note()
        hl.addStretch()
        sf, sl = card("Area status", "Live from reports")
        self.t = table(["Area", "Status", "Reports"])
        sl.addWidget(self.t)
        self.lay.addLayout(hrow((hf, 2), (sf, 3), gap=18))
        self.finish()

    def go(self):
        S["reports"].add(S["area"])
        L("Report: no power in " + AREAS[S["area"]][0])
        self.msg(f"Thank you. Report sent for {AREAS[S['area']][0]}. Reports so far: {len(S['reports'])}.", kind="ok")
        self.app.refresh()

    def refresh(self):
        bad = fault_areas()
        rows = []
        for k in sorted(AREAS, key=lambda k: AREAS[k][0]):
            st = pill("Fault", "bad") if k in bad else pill("Reported", "warn") if k in S["reports"] else pill("Normal", "ok")
            rows.append((AREAS[k][0], cellw(st), 1 if k in S["reports"] else 0))
        fill(self.t, rows, 46)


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
        self.a, self.bb = QTimeEdit(QTime(20, 0)), QTimeEdit(QTime(21, 0))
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
        if S["live"] is None:
            S["live"] = S["t"]
            self.msg(f"Outage started at {hhmm(S['t'])}. Tap again when the power is back.", kind="warn")
        else:
            a, b = S["live"], S["t"]
            if b <= a:
                return self.msg("Power-back time must be after the start time. Move the clock forward.", True)
            S["live"] = None
            self.entry(0, a, b)
        self.app.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save report", "my_home_outages.csv", "CSV (*.csv)")
        if path:
            self.write_csv(path)

    def write_csv(self, path):
        k, sm = S["area"], home_summary(S["area"])
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Date", "Start", "End", "Hours", "Within timetable (h)", "Outside timetable (h)"])
            for e in sm["log"]:
                s, u = home_split(k, e)
                w.writerow([home_date(e["d"]), hhmm(e["a"]), hhmm(e["b"]), f"{e['b'] - e['a']:g}", f"{s:g}", f"{u:g}"])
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
            rows.append((home_date(e["d"]), hhmm(e["a"]), hhmm(e["b"]), f"{e['b'] - e['a']:g} h", cellw(kind), cellw(d, Qt.AlignRight)))
        fill(self.t, rows, 50)
        live = S["live"] is not None
        self.live_btn.setObjectName("okbtn" if live else "primary")
        self.live_btn.setText("Power is back" if live else "Power just went out")
        self.live_btn.style().unpolish(self.live_btn)
        self.live_btn.style().polish(self.live_btn)
        self.live_hint.setText(f"Outage running since {hhmm(S['live'])}. Tap when the power returns." if live else
                               "One tap when it goes, one tap when it is back. Uses the clock above.")


class Inbox(Page):
    def __init__(self, app):
        super().__init__("Inbox", "Alerts arrive in order. Read the oldest first")
        self.app = app
        self.cnt = pill("0 waiting", "info")
        b = btn("Read next alert", "primary")
        b.clicked.connect(self.read)
        self.actions.addWidget(self.cnt)
        self.actions.addWidget(b)
        self.add_note()
        f, l = card("Alerts", "First in, first out")
        self.lst = ListBox()
        l.addWidget(self.lst)
        self.lay.addWidget(f)
        self.finish()

    def read(self):
        if not S["inbox"]:
            return self.msg("Your inbox is empty.", kind="ok")
        self.msg("Read: " + S["inbox"].pop(0), kind="info")
        self.app.refresh()

    def refresh(self):
        self.cnt.setText(f"{len(S['inbox'])} waiting")
        self.lst.set([(m, "primary", ("Oldest", "info") if i == 0 else None) for i, m in enumerate(S["inbox"])], "No new alerts.")


# ---------------------------------------------------------------- TECHNICIAN
def top_ticket():
    return max(S["tix"], key=lambda x: x[1]) if S["tix"] else None  # DSA: max-heap


class Tickets(Page):
    def __init__(self, app):
        super().__init__("My tickets", "Most severe repairs first")
        self.s1 = Stat("Open tickets", "primary")
        self.s2 = Stat("Most urgent", "bad")
        self.lay.addLayout(hrow(self.s1, self.s2))
        f, l = card("Repair queue")
        self.t = table(["Order", "Area", "Severity"])
        l.addWidget(self.t)
        self.lay.addWidget(f)
        self.finish()

    def refresh(self):
        q = sorted(S["tix"], key=lambda x: -x[1])
        fill(self.t, [(f"#{i + 1}", AREAS[k][0], cellw(sev_pill(sv))) for i, (k, sv) in enumerate(q)])
        self.s1.val.setText(str(len(q)))
        self.s1.note.setText("waiting for repair")
        self.s2.val.setText(AREAS[q[0][0]][0] if q else "None")
        self.s2.note.setText(f"severity {q[0][1]}" if q else "all clear")


class FaultMap(Page):
    def __init__(self, app, clickable=False, title="Fault map", sub="Red rings mark connected outage reports"):
        super().__init__(title, sub)
        self.app, self.clickable = app, clickable
        self.add_note()
        f, l = card("Network", "Three connected areas with no power raise a feeder fault")
        self.g = GraphView(self.toggle if clickable else None)
        l.addWidget(self.g)
        sf, sl = card("Reports")
        sf.setFixedWidth(360)
        self.lst = ListBox()
        sl.addWidget(self.lst)
        if clickable:
            ok, clr = btn("Confirm fault and warn users", "primary"), btn("Clear all reports", "ghost")
            ok.clicked.connect(self.confirm)
            clr.clicked.connect(self.clear)
            sl.addSpacing(6)
            sl.addWidget(ok)
            sl.addWidget(clr)
        sl.addStretch()
        self.lay.addLayout(hrow((f, 1), (sf, 0), gap=18))
        self.sticky = False
        self.finish()

    def toggle(self, k):
        S["reports"].symmetric_difference_update({k})
        self.sticky = False
        self.app.refresh()

    def confirm(self):
        bad = fault_areas()
        if not bad:
            self.sticky = True
            return self.msg("Nothing to confirm yet. A fault needs 3 connected reports.", True)
        for k in bad:
            if not any(x[0] == k for x in S["tix"]):
                S["tix"].append([k, 3])
        names = ", ".join(AREAS[k][0] for k in bad)
        S["inbox"].append(f"Feeder fault confirmed: {names}. Crews are working on it.")
        L("Fault confirmed: " + names)
        self.sticky = True
        self.msg(f"Fault confirmed. Tickets created and users warned: {names}", kind="danger")
        self.app.refresh()

    def clear(self):
        S["reports"].clear()
        L("All reports cleared")
        self.sticky = False
        self.app.refresh()

    def refresh(self):
        bad = fault_areas()
        self.g.hn, self.g.bad, self.g.hl = set(S["reports"]), bad, set()
        if not self.sticky:
            if bad:
                self.msg("FEEDER FAULT SUSPECTED: " + ", ".join(AREAS[k][0] for k in bad), kind="danger")
            else:
                self.msg(f"{len(S['reports'])} report(s) so far. Three connected areas raise a fault."
                         + (" Click areas on the map to add or remove reports." if self.clickable else ""), kind="info")
        self.lst.set([(AREAS[k][0], "bad" if k in bad else "warn", ("Fault", "bad") if k in bad else ("Reported", "warn"))
                      for k in sorted(S["reports"], key=lambda k: AREAS[k][0])], "No reports right now.")
        self.g.update()


class RepairRoute(Page):
    def __init__(self, app):
        super().__init__("Repair route", "Shortest route from the Gulberg depot to the most urgent ticket")
        self.add_note()
        f, l = card("Route map")
        self.g = GraphView()
        l.addWidget(self.g)
        rf, rl = card("Stops")
        rf.setFixedWidth(360)
        self.steps = ListBox()
        rl.addWidget(self.steps)
        rl.addStretch()
        self.lay.addLayout(hrow((f, 1), (rf, 0), gap=18))
        self.finish()

    def refresh(self):
        q = top_ticket()
        self.g.hl, self.g.hn = set(), {"GB"}
        if not q:
            self.msg("No open tickets, so no route is needed.", kind="ok")
            self.steps.set([("No open tickets.", "ok", None)])
        else:
            p, km = route("GB", q[0])
            self.g.hl = {frozenset((p[i - 1], p[i])) for i in range(1, len(p))}
            self.g.hn = set(p)
            self.msg(f"Route to {AREAS[q[0]][0]}: {km:.1f} km", kind="warn")
            self.steps.set([(AREAS[k][0] + ("  (depot)" if i == 0 else ""), "primary",
                             (f"{km:.1f} km", "ok") if i == len(p) - 1 else None) for i, k in enumerate(p)])
        self.g.update()


class UpdateStatus(Page):
    def __init__(self, app):
        super().__init__("Update status", "Mark the most urgent ticket as repaired. Users get a message in their inbox")
        self.app = app
        f, l = card("Current top ticket")
        self.info = lab("", "h1")
        l.addWidget(self.info)
        self.sev = QHBoxLayout()
        l.addLayout(self.sev)
        b = btn("Mark top ticket repaired", "primary")
        b.clicked.connect(self.done)
        l.addWidget(b, 0, Qt.AlignLeft)
        self.lay.addWidget(f)
        self.add_note()
        self.finish()

    def done(self):
        q = top_ticket()
        if not q:
            return self.msg("No open tickets to update.", True)
        k = q[0]
        S["tix"] = [x for x in S["tix"] if x[0] != k]
        S["reports"].discard(k)
        S["inbox"].append(f"Power restored in {AREAS[k][0]}. The repair is complete.")
        L(f"Ticket closed: {AREAS[k][0]} repaired")
        self.msg(f"Ticket closed for {AREAS[k][0]}. Users have been told.", kind="ok")
        self.app.refresh()

    def refresh(self):
        q = top_ticket()
        self.info.setText(AREAS[q[0]][0] if q else "No open tickets")
        while self.sev.count():
            w = self.sev.takeAt(0).widget()
            if w:
                w.deleteLater()
        if q:
            self.sev.addWidget(sev_pill(q[1]))
        self.sev.addStretch()


# ---------------------------------------------------------------- ADMIN
class Overview(Page):
    def __init__(self, app):
        super().__init__("Overview", "System status and the latest activity")
        self.cards = [Stat("Areas", "primary"), Stat("Accounts", "ok"),
                      Stat("Open reports", "warn"), Stat("Repair tickets", "bad")]
        self.lay.addLayout(hrow(*self.cards))
        tf, tl = card("System summary")
        self.t = table(["Item", "Value"])
        tl.addWidget(self.t)
        lf, ll = card("Recent activity", "Newest first")
        self.lg = ListBox()
        ll.addWidget(self.lg)
        self.lay.addLayout(hrow((tf, 1), (lf, 1), gap=18))
        self.finish()

    def refresh(self):
        vals = [len(AREAS), len(USERS), len(S["reports"]), len(S["tix"])]
        notes = ["monitored", "registered", "waiting for review", "open"]
        for c, v, n in zip(self.cards, vals, notes):
            c.val.setText(str(v))
            c.note.setText(n)
        fill(self.t, [("Areas", len(AREAS)), ("Feeder lines", len(EDGES)), ("Registered accounts", len(USERS)),
                      ("Open outage reports", len(S["reports"])), ("Open repair tickets", len(S["tix"])),
                      ("Alerts waiting in user inbox", len(S["inbox"]))], 46)
        self.lg.set([(x, "muted", None) for x in S["log"][:7]], "No activity yet.")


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
        if any(a < y and b > x for x, y in OUT[k]):
            return self.msg("This slot overlaps an existing outage. Change the times or delete the old slot.", True)
        OUT[k].append([a, b])
        OUT[k].sort()
        L(f"Added outage {hhmm(a)}-{hhmm(b)} in {AREAS[k][0]}")
        self.msg(f"Added {hhmm(a)} - {hhmm(b)} to {AREAS[k][0]}", kind="ok")
        self.app.refresh()

    def delete(self, i):
        k = self.cb.currentData()
        a, b = OUT[k].pop(i)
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


class Cables(Page):
    def __init__(self, app):
        super().__init__("Cable planner", "The cheapest layout that connects every area (minimum spanning tree)")
        self.add_note()
        f, l = card("Network")
        self.g = GraphView()
        l.addWidget(self.g)
        sf, sl = card("Chosen lines", "Shortest first")
        sf.setFixedWidth(360)
        self.lst = ListBox()
        sl.addWidget(self.lst)
        sl.addStretch()
        self.lay.addLayout(hrow((f, 1), (sf, 0), gap=18))
        self.finish()

    def refresh(self):
        self.g.hl, tot = kruskal()
        self.msg(f"Cheapest layout: {len(self.g.hl)} lines, {tot:.1f} km in total", kind="info")
        ws = {frozenset((a, b)): w for a, b, w in EDGES}
        self.lst.set([(" - ".join(AREAS[k][0] for k in sorted(e)), "primary", (f"{ws[e]:g} km", "info"))
                      for e in sorted(self.g.hl, key=lambda e: ws[e])])
        self.g.update()


class Users(Page):
    def __init__(self, app):
        super().__init__("User management", "Accounts are kept in alphabetical order. Search, add or delete")
        self.app = app
        f, l = card()
        self.q = QLineEdit()
        self.q.setPlaceholderText("Search username")
        self.q.textChanged.connect(self.refresh)
        l.addWidget(self.q)
        self.lay.addWidget(f)
        self.add_note()
        tf, tl = card("Accounts")
        self.t = table(["Username", "Role", ""])
        tl.addWidget(self.t)
        self.lay.addWidget(tf)
        af, al = card("Add an account", "Passwords are stored as salted hashes")
        self.un, self.pw, self.role = QLineEdit(), QLineEdit(), QComboBox()
        self.un.setPlaceholderText("New username")
        self.pw.setPlaceholderText("6+ characters")
        self.pw.setEchoMode(QLineEdit.Password)
        self.role.addItems(["User", "Technician", "Admin"])
        add = btn("Add user", "primary")
        add.clicked.connect(self.add)
        al.addLayout(hrow(field("Username", self.un), field("Password", self.pw), field("Role", self.role)))
        al.addWidget(add, 0, Qt.AlignLeft)
        self.lay.addWidget(af)
        self.finish()

    def add(self):
        n, p = self.un.text().strip().lower(), self.pw.text()
        if not n:
            return self.msg("Enter a username.", True)
        if n in USERS:
            return self.msg("This username is taken. Choose another one.", True)
        if len(p) < 6:
            return self.msg("The password needs at least 6 characters.", True)
        USERS[n] = new_user(p, self.role.currentText())
        L(f"Added {self.role.currentText()} account: {n}")
        self.un.clear()
        self.pw.clear()
        self.msg(f"Account {n} added. The password is stored as a salted hash.", kind="ok")
        self.app.refresh()

    def delete(self, n):
        if n == S["user"]:
            return self.msg("You cannot delete the account you are signed in with.", True)
        if QMessageBox.question(self, "Delete account", f"Delete the account '{n}'? This cannot be undone.") != QMessageBox.Yes:
            return
        USERS.pop(n, None)
        L("Deleted account: " + n)
        self.msg(f"Account {n} deleted.", kind="ok")
        self.app.refresh()

    def refresh(self):
        q = self.q.text().strip().lower()
        names = sorted(n for n in USERS if n.startswith(q))  # DSA: BST in-order
        rows = []
        for n in names:
            d = None
            if n != "admin" and n != S["user"]:
                d = btn("Delete", "dghost")
                d.clicked.connect(lambda _, x=n: self.delete(x))
            r = USERS[n][1]
            rows.append((n, cellw(pill(r, {"Admin": "bad", "Technician": "warn"}.get(r, "info"))), cellw(d, Qt.AlignRight) if d else ""))
        fill(self.t, rows, 50)


class Analytics(Page):
    def __init__(self, app):
        super().__init__("Analytics", "Areas ranked by outage hours today")
        f, l = card("Outage hours by area", "Ranked with merge sort")
        self.bars = BarChart()
        l.addWidget(self.bars)
        l.addStretch()
        tf, tl = card("Ranking")
        self.t = table(["Rank", "Area", "Hours", "Report"])
        hh = self.t.horizontalHeader()
        for c, wd in ((0, 70), (2, 90), (3, 140)):
            hh.setSectionResizeMode(c, QHeaderView.Fixed)
            self.t.setColumnWidth(c, wd)
        tl.addWidget(self.t)
        self.lay.addLayout(hrow((f, 1), (tf, 1), gap=18))
        self.finish()

    def refresh(self):
        ks = list(AREAS)
        keys = [round(sum(b - a for a, b in OUT[k]) * 100) * 100 + i for i, k in enumerate(ks)]  # hours*100, then area index
        order = s_merge(keys)[::-1]
        rows = [(AREAS[ks[x % 100]][0], (x // 100) / 100) for x in order]
        self.bars.set([(n, v, f"{v:g} h") for n, v in rows])
        fill(self.t, [(r + 1, n, f"{v:g} h", cellw(pill("Reported", "warn")) if ks[order[r] % 100] in S["reports"] else "-") for r, (n, v) in enumerate(rows)], 44)

class Announce(Page):
    def __init__(self, app):
        super().__init__("Announcements", "Messages go to every user's inbox in the order you send them")
        self.app = app
        f, l = card("New announcement")
        self.e = QLineEdit()
        self.e.setPlaceholderText("Write an announcement")
        self.e.returnPressed.connect(self.send)
        b = btn("Send to all users", "primary")
        b.clicked.connect(self.send)
        l.addLayout(hrow((self.e, 1), (b, 0)))
        self.lay.addWidget(f)
        self.add_note()
        hf, hl = card("Sent this session")
        self.hist = ListBox()
        hl.addWidget(self.hist)
        self.lay.addWidget(hf)
        self.finish()

    def send(self):
        v = self.e.text().strip()
        if not v:
            return self.msg("Write a message first.", True)
        S["inbox"].append("Announcement: " + v)
        S["sent"].insert(0, v)
        L("Announcement sent")
        self.e.clear()
        self.msg(f"Sent. {len(S['inbox'])} alert(s) now wait in the user inbox.", kind="ok")
        self.app.refresh()

    def refresh(self):
        self.hist.set([(m, "primary", None) for m in S["sent"][:6]], "Nothing sent yet.")


# ---------------------------------------------------------------- NEW PAGES (v5): promised in the proposal
def btnrow(*bs):
    box = QWidget()
    l = QHBoxLayout(box)
    l.setContentsMargins(6, 0, 6, 0)
    l.setSpacing(8)
    l.addStretch()
    for b in bs:
        l.addWidget(b)
    return box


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
                for k in sorted(AREAS, key=lambda k: AREAS[k][0]) if AREAS[k][0].lower().startswith(q)]
        fill(self.at, rows, 50, "No area matches")
        out = []
        for i, (a, b, w) in enumerate(EDGES):
            d = btn("Delete", "dghost")
            d.clicked.connect(lambda _, n=i: self.delete(n))
            out.append((AREAS[a][0], AREAS[b][0], f"{w:g} km", cellw(d, Qt.AlignRight)))
        fill(self.ft, out, 50)


class SortLab(Page):
    """ADMIN. All seven sorts on the same data, four data shapes."""
    NOTE = {"Random": "Random data: the O(n^2) sorts fall far behind, counting, radix and bucket win.",
            "Nearly sorted": "Nearly sorted data: insertion sort is almost linear here, bubble and selection still do all their work.",
            "Reversed": "Reversed data is the worst case for bubble and insertion sort.",
            "Few values (1, 2, 3)": "Only three different values, like the urgency levels: counting sort needs just one pass and three counters."}

    def __init__(self, app):
        super().__init__("Sorting lab", "All seven sorts race on exactly the same numbers")
        self.add_note()
        f, l = card("Set up the race")
        self.size = QComboBox()
        self.size.addItems(["500", "1000", "2000", "3000"])
        self.size.setCurrentIndex(2)
        self.kind = QComboBox()
        self.kind.addItems(list(self.NOTE))
        run = btn("Run the race", "primary")
        run.clicked.connect(self.run)
        l.addLayout(hrow((field("How many numbers", self.size), 1), (field("Shape of the data", self.kind), 1), (run, 0), gap=18))
        self.lay.addWidget(f)
        cf, cl = card("Time taken", "Shorter bar = faster. Every result is checked against Python's own sort")
        self.bars = BarChart()
        self.bars.hot = False
        cl.addWidget(self.bars)
        self.out = lab("Press 'Run the race' to start.", "rowt", True)
        cl.addWidget(self.out)
        tf, tl = card("Results")
        self.t = table(["Algorithm", "Complexity", "Time (ms)", "Result"])
        hh = self.t.horizontalHeader()
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        self.t.setColumnWidth(2, 130)
        hh.setSectionResizeMode(3, QHeaderView.Fixed)
        self.t.setColumnWidth(3, 130)
        tl.addWidget(self.t)
        self.lay.addWidget(cf)
        self.lay.addWidget(tf)
        self.finish()

    def run(self):
        n, kind = int(self.size.currentText()), self.kind.currentText()
        data = [random.randrange(1000) for _ in range(n)]
        if kind == "Nearly sorted":
            data.sort()
            for _ in range(max(1, n // 50)):
                i, j = random.randrange(n), random.randrange(n)
                data[i], data[j] = data[j], data[i]
        elif kind == "Reversed":
            data.sort(reverse=True)
        elif kind.startswith("Few"):
            data = [random.choice((1, 2, 3)) for _ in range(n)]
        want, rows = sorted(data), []
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            for name, fn in SORTS:
                t0 = time.perf_counter()
                r = fn(data)
                rows.append((name, (time.perf_counter() - t0) * 1000, r == want))
        finally:
            QApplication.restoreOverrideCursor()
        rows.sort(key=lambda x: x[1])
        best, worst = rows[0], rows[-1]
        self.bars.set([(f"{nm} sort", ms, f"{ms:.1f} ms") for nm, ms, _ in rows])
        fill(self.t, [(f"{nm} sort", COMPLEXITY[nm], f"{ms:.2f}",
                       cellw(pill("Fastest", "ok") if nm == best[0] else pill("Correct", "neutral") if ok else pill("Wrong", "bad")))
                      for nm, ms, ok in rows], 52)
        self.msg(f"{n:,} numbers sorted by 7 algorithms. All results correct." if all(x[2] for x in rows) else "A sort gave a wrong result. Check it.",
                 kind="ok" if all(x[2] for x in rows) else "danger")
        self.out.setText(f"Fastest: {best[0]} sort, {best[1]:.2f} ms. Slowest: {worst[0]} sort, {worst[1]:.1f} ms "
                         f"({worst[1] / max(best[1], .001):.0f} times slower). {self.NOTE[kind]}")


class LogBackup(Page):
    """ADMIN. Full activity log, save, backup and restore (files)."""
    def __init__(self, app):
        super().__init__("Activity log and backup", "Everything that happened, and a safe copy of your data")
        self.app = app
        self.s = [Stat("Log entries", "primary"), Stat("Data file", "ok"), Stat("Backup file", "warn")]
        self.lay.addLayout(hrow(*self.s))
        self.add_note()
        bf, bl = card("Data safety", "Data lives in files next to the program. Autosave runs on logout and when the window closes")
        b1, b2, b3, b4 = btn("Save data now", "primary"), btn("Create backup", "ghost"), btn("Restore from backup", "ghost"), btn("Export log (CSV)", "ghost")
        b1.clicked.connect(self.save)
        b2.clicked.connect(self.backup)
        b3.clicked.connect(self.restore)
        b4.clicked.connect(self.export)
        bl.addLayout(hrow(b1, b2, b3, b4, gap=12))
        self.lay.addWidget(bf)
        lf, ll = card("Activity log", "Newest first. Type to filter")
        self.q = QLineEdit()
        self.q.setPlaceholderText("Filter the log")
        self.q.textChanged.connect(self.refresh)
        ll.addWidget(self.q)
        self.lst = ListBox()
        ll.addWidget(self.lst)
        self.lay.addWidget(lf)
        self.finish()

    def save(self):
        ok = save_state()
        L("Data saved to file" if ok else "Saving failed")
        self.msg(f"Data saved to {os.path.basename(STATE_FILE)}." if ok else "Could not write the data file. Check the folder permissions.", not ok, "ok" if ok else None)
        self.app.refresh()

    def backup(self):
        ok = save_state(BACKUP_FILE)
        L("Backup created" if ok else "Backup failed")
        self.msg(f"Backup created: {os.path.basename(BACKUP_FILE)}." if ok else "Could not write the backup file.", not ok, "ok" if ok else None)
        self.app.refresh()

    def restore(self):
        if not os.path.exists(BACKUP_FILE):
            return self.msg("There is no backup yet. Press 'Create backup' first.", True)
        if QMessageBox.question(self, "Restore backup", "Replace the current data with the backup? Changes made after the backup are lost.") != QMessageBox.Yes:
            return
        if not load_state(BACKUP_FILE):
            return self.msg("The backup file could not be read. Nothing was changed.", True)
        L("Data restored from backup")
        self.msg("Data restored from the backup.", kind="ok")
        self.app.refresh()

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save log", "powerplan_log.csv", "CSV (*.csv)")
        if path:
            self.write_csv(path)

    def write_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Time", "Event"])
            for x in reversed(S["log"]):
                w.writerow([x[:5], x[5:].strip()])
        self.msg(f"Log saved: {path}", kind="ok")

    def refresh(self):
        q = self.q.text().strip().lower()
        rows = [x for x in S["log"] if q in x.lower()]
        self.s[0].val.setText(str(len(S["log"])))
        self.s[0].note.setText("events recorded")
        for st, p in ((self.s[1], STATE_FILE), (self.s[2], BACKUP_FILE)):
            ft = file_time(p)
            st.val.setText("Saved" if ft else "None")
            st.note.setText(ft or "not created yet")
        self.lst.set([(x, "muted", None) for x in rows[:60]], "No matching entries.")


# ---------------------------------------------------------------- SERVICES HOME (first screen of every role)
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


# ============================ MAIN WINDOW ============================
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
                   ("Fault dashboard", lambda a: FaultMap(a, True, "Fault dashboard", "Click an area on the map to add or remove a report"),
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


class LoginBrand(QFrame):
    """Left brand panel: flat black with an aqua edge and the feature list."""
    def __init__(self):
        super().__init__()
        self.setObjectName("loginbrand")
        v = QVBoxLayout(self)
        v.setContentsMargins(72, 64, 64, 48)
        v.setSpacing(0)
        nm = lab("PowerPlan")
        nm.setStyleSheet("color:white;font-size:36px;font-weight:700;")
        v.addWidget(nm)
        bar = QFrame()
        bar.setFixedSize(72, 5)
        bar.setStyleSheet("background:#00E5D4;")
        v.addSpacing(6)
        v.addWidget(bar)
        v.addStretch(2)
        h = lab("Other apps tell you when the light goes.", wrap=True)
        h.setStyleSheet("color:#A8B8B8;font-size:22px;font-weight:500;")
        v.addWidget(h)
        h2 = lab("PowerPlan tells you what to do about it.", wrap=True)
        h2.setStyleSheet("color:white;font-size:42px;font-weight:700;")
        v.addWidget(h2)
        v.addSpacing(38)
        for n, (t1, t2) in enumerate((("Daily plan around every outage", "Urgent tasks get the power hours, the rest move to the dark."),
                                      ("My Home outage journal", "Log what really happened and see when your power fails."),
                                      ("UPS and nearest power", "Know what to keep on, and where to go when nothing works."),
                                      ("Live fault alerts", "Connected reports reveal feeder faults before anyone calls."))):
            r = QHBoxLayout()
            r.setSpacing(16)
            num = lab(f"{n + 1:02d}")
            num.setFixedWidth(44)
            num.setStyleSheet(f"color:#00E5D4;font-family:{MONO};font-size:22px;font-weight:700;")
            r.addWidget(num, 0, Qt.AlignTop)
            col = QVBoxLayout()
            col.setSpacing(2)
            a = lab(t1)
            a.setStyleSheet("color:white;font-size:19px;font-weight:700;")
            b = lab(t2, wrap=True)
            b.setStyleSheet("color:#A8B8B8;font-size:16px;")
            col.addWidget(a)
            col.addWidget(b)
            r.addLayout(col, 1)
            v.addLayout(r)
            v.addSpacing(18)
        v.addStretch(3)
        ft = lab("Data Structures and Algorithms project  |  UET Lahore")
        ft.setStyleSheet("color:#7F9090;font-size:14px;")
        v.addWidget(ft)


class LoginView(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.remember, self.fails = win, "", 0
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(LoginBrand(), 11)
        right = QFrame()
        right.setObjectName("loginright")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setAlignment(Qt.AlignCenter)
        box = QWidget()
        box.setFixedWidth(480)
        bl = QVBoxLayout(box)
        bl.setSpacing(6)
        bl.setContentsMargins(0, 0, 0, 0)
        w1 = lab("Sign in")
        w1.setStyleSheet("font-size:40px;font-weight:700;")
        bl.addWidget(w1)
        bl.addWidget(lab("Plan your day around the power cuts", "sub", True))
        bl.addSpacing(24)
        bl.addWidget(lab("Username", "hint"))
        self.u = QLineEdit()
        self.u.setPlaceholderText("Enter your username")
        bl.addWidget(self.u)
        bl.addSpacing(8)
        bl.addWidget(lab("Password", "hint"))
        self.p = QLineEdit()
        self.p.setPlaceholderText("Enter your password")
        self.p.setEchoMode(QLineEdit.Password)
        self.p.returnPressed.connect(self.go)
        bl.addWidget(self.p)
        row = QHBoxLayout()
        self.rem = QCheckBox("Remember me")
        self.show = QCheckBox("Show password")
        self.show.toggled.connect(lambda on: self.p.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        row.addWidget(self.rem)
        row.addStretch()
        row.addWidget(self.show)
        bl.addSpacing(4)
        bl.addLayout(row)
        self.err = lab("", wrap=True)
        self.err.setStyleSheet(f"color:{P0['bad']};font-weight:700;font-size:15px;")
        bl.addWidget(self.err)
        b = btn("Sign in", "primary")
        b.setStyleSheet("padding:14px 22px 12px 22px;font-size:18px;")
        b.clicked.connect(self.go)
        self.signin = b
        bl.addWidget(b)
        bl.addSpacing(18)
        demo, dl = card()
        dl.setContentsMargins(18, 16, 18, 16)
        dl.setSpacing(10)
        dl.addWidget(lab("Demo accounts. Click one to fill the form", "hint"))
        chips = QHBoxLayout()
        for text, u, pw in (("Admin", "admin", "admin123"), ("User", "jaweria", "user123"), ("Technician", "tariq", "tech123")):
            c = btn(text, "ghost")
            c.clicked.connect(lambda _, a=u, b_=pw: (self.u.setText(a), self.p.setText(b_)))
            chips.addWidget(c)
        dl.addLayout(chips)
        bl.addWidget(demo)
        rl.addWidget(box)
        root.addWidget(right, 9)

    def go(self):
        n = self.u.text().strip().lower()
        if not self.signin.isEnabled():
            return
        if not check_pw(n, self.p.text()):
            self.fails += 1
            if self.fails >= 3:
                self.signin.setEnabled(False)
                QTimer.singleShot(10000, self.unlock)
                return self.err.setText("Too many wrong attempts. Sign-in is locked for 10 seconds.")
            return self.err.setText(f"Wrong username or password. {3 - self.fails} attempt(s) left before a short lock.")
        self.fails = 0
        self.err.setText("")
        self.remember = n if self.rem.isChecked() else ""
        self.p.clear()
        self.win.login(n, USERS[n][1])

    def unlock(self):
        self.fails = 0
        self.signin.setEnabled(True)
        self.err.setText("You can try again now.")

    def reset(self):
        self.u.setText(self.remember)
        self.p.clear()
        self.err.setText("")


class Window(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle("PowerPlan")
        self.resize(1440, 880)
        self.setMinimumSize(1366, 768)
        self.login_view = LoginView(self)
        self.addWidget(self.login_view)
        self.app_view = AppView(self)
        self.addWidget(self.app_view)

    def login(self, name, role):
        S["user"], S["role"] = name, role
        L(f"{name} signed in ({role})")
        self.app_view.load(role)
        self.setCurrentIndex(1)

    def closeEvent(self, e):
        save_state()
        super().closeEvent(e)

    def logout(self):
        L(f"{S['user']} signed out")
        save_state()
        self.app_view.timer.stop()
        self.app_view.sync_buttons()
        self.login_view.reset()
        self.setCurrentIndex(0)


if __name__ == "__main__":
    if "--fresh" not in sys.argv:
        load_state()
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 12))
    app.setStyleSheet(build_style())
    w = Window()
    w.showMaximized()
    sys.exit(app.exec_())
