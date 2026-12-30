"""Hand-painted charts: ring, bars, hour strip, timeline."""

from PyQt5.QtGui import QBrush, QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtWidgets import QWidget
from data.seed_data import OUT, S
from services.planner import hhmm, make_plan
from ui.theme import C, qf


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

    def chips(self):
        """Place each task label in the first row where it does not touch another one."""
        fm = QFontMetrics(qf(12, QFont.DemiBold))
        h, w = fm.height() + 14, self.width()
        ends, out = [], []
        for a, b, tk in make_plan(S["area"], S["tasks"])[0]:
            left, right = (8 + (w - 16) * t / 24 for t in (a, b))
            lw = fm.horizontalAdvance(f"{tk['n']}  {hhmm(a)}") + 48
            lx = min(max(left, 8), w - 8 - lw)
            row = next((i for i, e in enumerate(ends) if lx > e + 8), len(ends))
            ends[row:row + 1] = [lx + lw]
            out.append((a, b, tk, lx, 144 + row * (h + 10), lw, h))
        return out, len(ends), h

    def fit(self):
        """Grow the chart so the labels never run into the legend."""
        _, rows, h = self.chips()
        self.setMinimumHeight(max(370, 144 + rows * (h + 10) + 60))
        self.update()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        x = lambda t: 8 + (w - 16) * t / 24
        top, bh = 60, 50
        p.setFont(QFont("Consolas", 11, QFont.Bold))
        for h in range(0, 25, 2):
            p.setPen(QPen(QColor(C["line"]), 1, Qt.DashLine))
            p.drawLine(QPointF(x(h), top - 6), QPointF(x(h), self.height() - 44))
            p.setPen(QColor(C["muted"]))
            al = Qt.AlignLeft if h == 0 else Qt.AlignRight if h == 24 else Qt.AlignCenter
            lx0 = x(h) if h == 0 else x(h) - 64 if h == 24 else x(h) - 32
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
        chips = []
        for a, b, tk, lx, ly, lw, ch in self.chips()[0]:
            col = QColor(C["primary"] if tk["p"] else C["ink"])
            blk = QRectF(x(a), top + bh + 12, max(8, x(b) - x(a)), 10)
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRect(blk)
            cx = min(max(blk.center().x(), lx + 14), lx + lw - 14)
            p.setPen(QPen(col, 2))
            p.drawLine(QPointF(blk.center().x(), blk.bottom()), QPointF(cx, ly))
            chips.append((lx, ly, lw, ch, col, f"{tk['n']}  {hhmm(a)}"))
        for lx, ly, lw, ch, col, text in chips:
            pill_r = QRectF(lx, ly, lw, ch)
            p.setBrush(QColor(C["surface"]))
            p.setPen(QPen(QColor(C["muted"]), 1.5))
            p.drawRoundedRect(pill_r, 4, 4)
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRect(QRectF(lx + 10, ly + ch / 2 - 7, 14, 14))
            p.setPen(QColor(C["text"]))
            p.setFont(qf(12, QFont.DemiBold))
            p.drawText(QRectF(lx + 32, ly, lw - 34, ch), Qt.AlignVCenter | Qt.AlignLeft, text)
        nx = x(S["t"])
        p.setPen(QPen(QColor(C["text"]), 3))
        p.drawLine(QPointF(nx, top - 10), QPointF(nx, top + bh + 8))
        chip = QRectF(min(max(nx - 32, 0), w - 64), top - 36, 64, 26)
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
