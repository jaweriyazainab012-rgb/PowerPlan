"""Manual and automatic reminders, kept in time order by a red-black tree."""

from dsa.red_black_tree import RedBlackTree
from data.seed_data import OUT, S
from services.planner import hhmm


def all_reminders(k):
    """Manual reminders plus automatic ones 30 min before each outage, ordered by time.
    Each reminder goes into a red-black tree (key = time, then arrival number); the in-order walk gives the list."""
    tree, n = RedBlackTree(), 0
    for x in S["rem"]:
        tree.insert((x["t"], n), dict(t=x["t"], text=x["text"], auto=False, ref=x))
        n += 1
    if S["settings"].get("auto_remind"):
        for a, b in OUT[k]:
            if a - .5 >= 6:
                tree.insert((a - .5, n), dict(t=a - .5, text=f"Outage at {hhmm(a)}. Charge your devices", auto=True, ref=None))
                n += 1
    return [v for _, v in tree.inorder()]
