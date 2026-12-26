"""Manual and automatic reminders."""

from data.seed_data import OUT, S
from services.planner import hhmm


def all_reminders(k):
    """Manual reminders plus automatic ones 30 min before each outage.  DSA: red-black tree, in-order walk."""
    r = [dict(t=x["t"], text=x["text"], auto=False, ref=x) for x in S["rem"]]
    if S["settings"].get("auto_remind"):
        r += [dict(t=a - .5, text=f"Outage at {hhmm(a)}. Charge your devices", auto=True, ref=None) for a, b in OUT[k] if a - .5 >= 6]
    return sorted(r, key=lambda x: x["t"])
