"""Large digital clock for the clock bar: hours, minutes, running seconds and date."""

from datetime import datetime
from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter
from PyQt5.QtWidgets import QWidget

# The clock keeps a dark display in both themes, like a real device screen.
FACE, EDGE, DIGITS, DIM = "#040A0B", "#1F3A3D", "#FFFFFF", "#8FA9A9"
LIVE, SIM = "#00E5D4", "#FFB938"


def font(px, weight=QFont.Bold, family="Consolas"):
    f = QFont(family)
    if family == "Consolas":
        f.setStyleHint(QFont.Monospace)
    f.setPixelSize(px)
    f.setWeight(weight)
    return f


class ClockFace(QWidget):
    def __init__(self):
        super().__init__()
        self.hm, self.sec, self.date, self.live = "00:00", 0, "", True
        self.setFixedSize(340, 84)

    def set_time(self, hm, sec, live):
        date = datetime.now().strftime("%A, %d %b")
        new = (hm, sec, date, live)
        if new != (self.hm, self.sec, self.date, self.live):
            self.hm, self.sec, self.date, self.live = new
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        accent = QColor(LIVE if self.live else SIM)
        p.setPen(QColor(EDGE))
        p.setBrush(QColor(FACE))
        p.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, self.height() - 1), 12, 12)

        # big hours and minutes
        big, small = font(52), font(30)
        x, base = 16, 58
        p.setFont(big)
        p.setPen(QColor(DIGITS))
        p.drawText(x, base, self.hm)
        x += QFontMetrics(big).horizontalAdvance(self.hm) + 3

        # running seconds in the accent colour
        text = f":{self.sec:02d}"
        p.setFont(small)
        p.setPen(accent)
        p.drawText(x, base, text)
        x += QFontMetrics(small).horizontalAdvance(text) + 14

        # status and date on the right
        p.setBrush(accent)
        p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(x, 23, 9, 9))
        p.setPen(accent)
        p.setFont(font(14, QFont.Bold, "Segoe UI"))
        p.drawText(x + 15, 33, "LIVE" if self.live else "PREVIEW")
        p.setPen(QColor(DIM))
        p.setFont(font(12, QFont.DemiBold, "Segoe UI"))
        day, rest = self.date.split(", ") if self.date else ("", "")
        p.drawText(x, 50, day)
        p.drawText(x, 66, rest)

        # seconds bar: fills once every minute
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(EDGE))
        track = self.width() - 32
        p.drawRoundedRect(QRectF(16, 73, track, 4), 2, 2)
        if self.live:
            p.setBrush(accent)
            p.drawRoundedRect(QRectF(16, 73, track * (self.sec + 1) / 60, 4), 2, 2)

