"""PowerPlan: start the app."""

import sys
import traceback
from PyQt5.QtWidgets import QApplication, QMessageBox, QStackedWidget
from PyQt5.QtGui import QFont
from data.seed_data import S
from services.activity_log import L
from services.storage import load_state, save_state
from ui.app_view import AppView
from ui.login import LoginView
from ui.theme import build_style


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

    def crash_guard(kind, value, tb):
        """An unexpected error shows a message instead of closing the whole app."""
        traceback.print_exception(kind, value, tb)
        QMessageBox.warning(None, "PowerPlan", "Something unexpected happened, so the last action was cancelled.\nYour saved data is safe. Please try again.\n\nDetails: " + f"{kind.__name__}: {value}")
    sys.excepthook = crash_guard
    app.setFont(QFont("Segoe UI", 12))
    app.setStyleSheet(build_style())
    w = Window()
    w.showMaximized()
    sys.exit(app.exec_())
