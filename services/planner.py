"""Planner: places the user's tasks into power windows and outage windows.

How it works:
  1. Outage slots + day range  ->  free slots (power or outage).
  2. Tasks go into a MAX-HEAP, so the most urgent task always comes out first.
  3. A task that needs power goes into the EARLIEST power window that fits.
     A task that does not need power goes into outage time first.
  4. A task that fits nowhere is put in a LinkedQueue (waiting tasks).
  5. The placed tasks are sorted by start time (insertion sort).

Times are stored as minutes since midnight (08:30 -> 510).

"""

from dataclasses import dataclass

from dsa.heap import MaxHeap                       # HEAP
from dsa.linked_queue import LinkedQueue
from dsa.sorting import insertion_sort

URGENCY_NAMES = {3: "High", 2: "Medium", 1: "Low"}
DAY_START = 6 * 60          # 06:00
DAY_END = 23 * 60           # 23:00
# small helpers
def to_minutes(hhmm):
    """'08:30' -> 510"""
    h, m = hhmm.strip().split(":")
    h, m = int(h), int(m)
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"Invalid time: {hhmm}")
    return h * 60 + m


def to_hhmm(minutes):
    """510 -> '08:30'"""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


@dataclass
class Task:
    name: str
    minutes: int                # how long it takes
    urgency: int = 2            # 3 = High, 2 = Medium, 1 = Low
    needs_power: bool = True    # False = can be done during an outage

    def __post_init__(self):
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Task name cannot be empty")
        if self.urgency not in (1, 2, 3):
            raise ValueError("Urgency must be 1, 2 or 3")
        if self.minutes <= 0:
            raise ValueError("Duration must be more than 0 minutes")

    def to_dict(self):
        return {"name": self.name, "minutes": self.minutes,
                "urgency": self.urgency, "needs_power": self.needs_power}

    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], int(d["minutes"]), int(d.get("urgency", 2)),
                   bool(d.get("needs_power", True)))


@dataclass
class PlacedTask:
    task: Task
    start: int
    end: int
    in_outage: bool

    def line(self):
        where = "outage, no power needed" if self.in_outage else "power available"
        return f"{to_hhmm(self.start)} - {to_hhmm(self.end)}  {self.task.name} ({where})"


@dataclass
class PlanResult:
    placed: list            # PlacedTask objects, sorted by start time
    waiting: LinkedQueue    # Tasks that did not fit anywhere


#  turn outage slots into free slots
def build_free_slots(outages, day_start=DAY_START, day_end=DAY_END):
    """outages: list of (start, end) in minutes.
    Returns a list of [start, end, is_outage] covering the whole day."""
    clean = []
    for s, e in outages:
        s, e = max(s, day_start), min(e, day_end)
        if e > s:
            clean.append((s, e))
    clean = insertion_sort(clean, key=lambda slot: slot[0])

    slots = []
    cursor = day_start
    for s, e in clean:
        if s > cursor:
            slots.append([cursor, s, False])           # power window
        s = max(s, cursor)                             # handle overlapping outages
        if e > s:
            slots.append([s, e, True])                 # outage window
        cursor = max(cursor, e)
    if cursor < day_end:
        slots.append([cursor, day_end, False])
    return slots


def _cut_before(slots, start_from):
    """Remove the part of the day that has already passed."""
    out = []
    for s, e, outage in slots:
        if e <= start_from:
            continue
        out.append([max(s, start_from), e, outage])
    return out



# place tasks
def _place(task, slots, want_outage):
    """Put task in the earliest slot of the wanted kind that is long enough.
    Shrinks that slot. Returns a PlacedTask or None."""
    for slot in slots:
        if slot[2] != want_outage:
            continue
        if slot[1] - slot[0] >= task.minutes:
            start = slot[0]
            slot[0] += task.minutes                    # slot gets smaller
            return PlacedTask(task, start, start + task.minutes, want_outage)
    return None


def _pop_in_urgency_order(tasks):
    """Max-heap: most urgent first. Ties keep the order the user typed them."""
    heap = MaxHeap()                                   # HEAP
    for index, task in enumerate(tasks):
        heap.push(task.urgency * 1000 - index, task)   # HEAP
    while not heap.is_empty():
        yield heap.pop()                               # HEAP


def plan_day(tasks, outages, start_from=DAY_START, day_start=DAY_START, day_end=DAY_END):
    """Main function used by the My Day screen.

    tasks      list of Task
    outages    list of (start_minute, end_minute)
    start_from the planner will not place anything before this time ("now")
    """
    slots = _cut_before(build_free_slots(outages, day_start, day_end), start_from)

    need_power = [t for t in tasks if t.needs_power]
    no_power = [t for t in tasks if not t.needs_power]

    placed = []
    waiting = LinkedQueue()

    # power tasks first, so tasks that can wait for an outage never steal power time
    for task in _pop_in_urgency_order(need_power):
        result = _place(task, slots, want_outage=False)
        if result:
            placed.append(result)
        else:
            waiting.enqueue(task)

    # no-power tasks: outage time first, power time only if there is no outage space
    for task in _pop_in_urgency_order(no_power):
        result = _place(task, slots, want_outage=True) or _place(task, slots, want_outage=False)
        if result:
            placed.append(result)
        else:
            waiting.enqueue(task)

    placed = insertion_sort(placed, key=lambda p: p.start)
    return PlanResult(placed, waiting)


def add_task_to_plan(current_tasks, new_task, outages, start_from=DAY_START):
    """Add ONE task and re-plan. Returns (all_tasks, PlanResult)."""
    all_tasks = list(current_tasks) + [new_task]
    return all_tasks, plan_day(all_tasks, outages, start_from)


# ---------------------------------------------------------------------------
# text views (used by My Day and the demo)
# ---------------------------------------------------------------------------
def day_bar(outages, day_start=DAY_START, day_end=DAY_END):
    """One character per 30 minutes: █ = power, ░ = outage."""
    bar = ""
    for block in range(day_start, day_end, 30):
        hit = any(s < block + 30 and e > block for s, e in outages)
        bar += "░" if hit else "█"
    return bar


def plan_lines(result):
    lines = [p.line() for p in result.placed]
    for task in result.waiting:
        lines.append(f"-- waiting: {task.name} ({task.minutes} min, "
                     f"{URGENCY_NAMES[task.urgency]}) did not fit today")
    return lines