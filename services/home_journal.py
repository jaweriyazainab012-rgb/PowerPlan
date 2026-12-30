"""My Home journal: real outages against the official timetable."""

from datetime import datetime, timedelta
from dsa.red_black_tree import RedBlackTree
from data.seed_data import OUT, S


def in_slot(k, t):
    return any(a <= t < b for a, b in OUT[k])


def _journal_tree():
    """Red-black tree of the journal, key = (day, start hour, arrival number)."""
    tree = RedBlackTree()
    for i, e in enumerate(S["home"]):
        tree.insert((e["d"], e["a"], i), e)
    return tree


def home_log():
    """Journal in time order: in-order walk of the red-black tree."""
    return [e for _, e in _journal_tree().inorder()]


def home_overlaps(e):
    """True if the new entry overlaps one already in the journal. Only its two neighbours in the tree need checking."""
    tree = _journal_tree()
    before = tree.floor((e["d"], e["a"], float("inf")))      # last entry starting at or before it
    if before and before[1]["d"] == e["d"] and before[1]["b"] > e["a"]:
        return True
    after = tree.ceiling((e["d"], e["a"], float("inf")), strict=True)   # first entry starting after it
    return bool(after and after[1]["d"] == e["d"] and after[1]["a"] < e["b"])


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
