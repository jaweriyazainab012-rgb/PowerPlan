"""Recently viewed areas (linked list)."""

from data.seed_data import S


def touch_area(k):
    """Recently viewed areas, newest first (linked list: remove, then put at the front, keep 8)."""
    h = S["areahist"]
    h.remove(k)
    h.prepend(k)
    h.trim(8)
