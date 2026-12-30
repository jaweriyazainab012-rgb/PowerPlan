"""Users screen."""

from PyQt5.QtWidgets import QComboBox, QLineEdit, QMessageBox
from PyQt5.QtCore import Qt
from data.seed_data import S
from services.activity_log import L
from services.auth import USERS, new_user
from services.directory import search_users
from ui.base_page import Page
from ui.widgets import btn, card, cellw, field, fill, hrow, pill, table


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
        names = search_users(q)  # BST: in-order walk of the names that start with q
        rows = []
        for n in names:
            d = None
            if n != "admin" and n != S["user"]:
                d = btn("Delete", "dghost")
                d.clicked.connect(lambda _, x=n: self.delete(x))
            r = USERS[n][1]
            rows.append((n, cellw(pill(r, {"Admin": "bad", "Technician": "warn"}.get(r, "info"))), cellw(d, Qt.AlignRight) if d else ""))
        fill(self.t, rows, 50)
