"""Planning engine: max-heap for urgency, linked list timeline, queue for tasks that did not fit."""

from dsa.linked_list import LinkedList
from dsa.linked_queue import LinkedQueue
from dsa.heap import MaxHeap
from data.seed_data import OUT


def hhmm(x):
    m = round(x * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def has_power(k, t):
    return not any(a <= t < b for a, b in OUT[k])


def make_plan(k, tasks):
    """Own structures: max-heap picks the most urgent task, linked list keeps the timeline sorted
    (insertion step), queue holds tasks that did not fit.  Returns (timeline list, waiting list)."""
    P, O, c = [], [], 6
    for a, b in OUT[k]:
        if a > c:
            P.append([c, a])
        O.append([a, b])
        c = b
    if c < 22:
        P.append([c, 22])
    heap = MaxHeap()
    for i, tk in enumerate(tasks):
        heap.push((tk["u"], -i), tk)          # most urgent first, earlier task first on a tie
    timeline, waiting = LinkedList(), LinkedQueue()
    while not heap.is_empty():
        tk = heap.pop()
        W = P if tk["p"] else O
        w = next((w for w in W if w[1] - w[0] >= tk["d"] - 1e-9), None)
        if w:
            timeline.insert_sorted((w[0], w[0] + tk["d"], tk), key=lambda r: r[0])
            w[0] += tk["d"]
        else:
            waiting.enqueue(tk)
    return timeline.to_list(), waiting.to_list()


def plan_fit(k, tasks):
    """0-100 score: 60% share of tasks that found a slot + 40% share of HIGH-urgency tasks placed."""
    if not tasks:
        return 100
    plan, wait = make_plan(k, tasks)
    hi = [x for x in tasks if x["u"] == 3]
    hi_ok = sum(1 for _, _, tk in plan if tk["u"] == 3)
    return round(60 * len(plan) / len(tasks) + 40 * (hi_ok / len(hi) if hi else 1))
