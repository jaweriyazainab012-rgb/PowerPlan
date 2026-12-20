"""Login screen."""

from PyQt5.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer, Qt
from services.auth import USERS, check_pw
from ui.theme import MONO, P0
from ui.widgets import btn, card, lab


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
