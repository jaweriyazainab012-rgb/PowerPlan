"""Save, load, backup and restore (JSON files in data/)."""

import json
import os
from datetime import datetime
from dsa.linked_list import LinkedList
from dsa.linked_queue import LinkedQueue
from data.seed_data import AREAS, EDGES, OUT, S
from services.auth import USERS


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


STATE_FILE = os.path.join(DATA_DIR, "powerplan_data.json")


BACKUP_FILE = os.path.join(DATA_DIR, "powerplan_backup.json")


PERSIST = ("tasks", "home", "inbox", "tix", "sent", "log", "fav", "areahist", "rem", "settings")


def save_state(path=None):
    path = path or STATE_FILE
    try:
        d = {k: _plain(S[k]) for k in PERSIST}
        d["log"] = S["log"].to_list()[:500]
        d["reports"] = sorted(S["reports"])
        d["users"] = {n: list(v) for n, v in USERS.items()}
        d["out"] = OUT
        d["edges"] = [list(e) for e in EDGES]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
        return True
    except OSError:
        return False


def load_state(path=None):
    """Returns True when a valid file was loaded. A broken file is ignored, the demo data stays."""
    path = path or STATE_FILE
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        users = {n: tuple(v) for n, v in d["users"].items()}
        out = {k: [list(x) for x in v] for k, v in d["out"].items()}
        edges = [(a, b, float(w)) for a, b, w in d["edges"]]
        if set(out) != set(AREAS) or not users or any(len(v) != 3 for v in users.values()):
            return False
        for k in PERSIST:
            if k in d:
                S[k] = _wrap(k, d[k])
        S["reports"] = set(d.get("reports", []))
        USERS.clear()
        USERS.update(users)
        OUT.clear()
        OUT.update(out)
        EDGES[:] = edges
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def file_time(path):
    try:
        return datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d %b %H:%M")
    except OSError:
        return None


def _plain(v):
    """Linked structures are saved as plain lists."""
    return v.to_list() if hasattr(v, "to_list") else v


def _wrap(key, value):
    """Turn a saved list back into the right own structure."""
    if key == "inbox":
        return LinkedQueue.from_list(value)
    if key in ("log", "fav", "areahist"):
        return LinkedList.from_list(value)
    return value
