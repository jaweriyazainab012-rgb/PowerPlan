"""UPS planner logic: devices ranked with a max-heap."""

from dsa.heap import MaxHeap
from data.seed_data import DEVICES


PRIORITY = {"Wi-Fi router": 5, "Laptop": 4, "LED bulb": 3, "Fan": 2, "Fridge": 1}   # higher = keep on first


def ranked_devices():
    """Devices from highest to lowest priority, taken out of a max-heap."""
    h = MaxHeap()
    for i, (name, watts) in enumerate(DEVICES):
        h.push((PRIORITY.get(name, 0), -i), (name, watts))
    return h.drain()


def plan_ups(battery_wh, hours):
    """Go through devices by priority. A device stays on only if the battery still lasts the outage.
    Returns [(name, watts, kept_on, watts_already_on_before_it)]."""
    out, total = [], 0
    for name, watts in ranked_devices():
        keep = (total + watts) * hours <= battery_wh
        out.append((name, watts, keep, total))
        if keep:
            total += watts
    return out
