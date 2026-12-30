"""Colours, fonts, icons and the stylesheet (dark / light)."""

import os
import tempfile
from PyQt5.QtGui import QColor, QFont, QPainter, QPen, QPixmap, QPolygonF
from PyQt5.QtCore import QPointF, Qt


FONT = "'Segoe UI','Calibri','Helvetica Neue',Arial,sans-serif"      # used in the stylesheet


MONO = "'Consolas','Menlo','DejaVu Sans Mono','Courier New',monospace"  # times, numbers, tile numbers


FAMILY = "Segoe UI"                                                    # used by the hand-painted charts


def qf(pt, weight=QFont.Normal):
    return QFont(FAMILY, pt, weight)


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
#clockbar{{background:{c['surface2']};border-bottom:3px solid {c['primary']};}} #clockbar QLabel{{background:transparent;}}
#bigtime{{font-family:{MONO};font-size:44px;font-weight:700;color:{c['primary']};}}
#clockmode{{font-size:14px;font-weight:700;color:{c['muted']};}}
#playbtn{{background:{c['primary']};color:{c['onp']};border:none;border-radius:6px;font-size:22px;font-weight:700;}}
#playbtn:hover{{background:{c['primary_d']};}}
#nowbtn{{background:{c['surface']};color:{c['primary']};border:2px solid {c['primary']};border-radius:6px;font-size:20px;font-weight:700;}}
#nowbtn:hover{{background:{rgba(c['primary'], .15)};}}
#timeslider::groove:horizontal{{height:12px;background:{c['line']};border-radius:6px;}}
#timeslider::sub-page:horizontal{{background:{c['primary']};border-radius:6px;}}
#timeslider::handle:horizontal{{background:{c['text']};width:24px;height:32px;margin:-10px 0;border-radius:6px;}}
QMessageBox{{background:{c['surface']};}} QMessageBox QLabel{{background:transparent;color:{c['text']};}}
QMessageBox QPushButton{{background:{c['primary']};color:{c['onp']};border:none;border-radius:4px;padding:8px 28px;font-weight:700;}}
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


P0 = THEMES["light"]
