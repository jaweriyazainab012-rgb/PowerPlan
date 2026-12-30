"""Activity log: new lines go to the front of a linked list."""

from datetime import datetime
from data.seed_data import S


def L(msg):
    """Add one line at the front of the activity log (linked list)."""
    S["log"].prepend(f"{datetime.now():%H:%M}    {msg}")
