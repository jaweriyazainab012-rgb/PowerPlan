"""Network map of areas and feeder lines."""

from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtWidgets import QWidget
from data.seed_data import AREAS, EDGES, S
from services.planner import has_power
from ui.theme import C, qf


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
