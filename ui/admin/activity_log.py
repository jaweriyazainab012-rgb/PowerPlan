"""Activity Log screen."""

import csv
import os
from PyQt5.QtWidgets import QFileDialog, QLineEdit, QMessageBox
from data.seed_data import S
from services.activity_log import L
from services.storage import BACKUP_FILE, STATE_FILE, file_time, load_state, save_state
from ui.base_page import Page
from ui.widgets import ListBox, Stat, btn, card, hrow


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
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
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
