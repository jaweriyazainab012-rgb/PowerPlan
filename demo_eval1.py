"""Evaluation 1 demo (no window needed):  python demo_eval1.py
Shows every Evaluation 1 structure working: hash table, linked list, heaps, queue, stacks, 7 sorts,
planning engine, UPS planner, file storage."""
import os, random, tempfile, time
from dsa.hash_table import HashTable
from dsa.linked_list import LinkedList
from dsa.heap import MaxHeap, TicketHeap
from dsa.linked_queue import LinkedQueue
from dsa.stack import Stack
from dsa.sorting import SORTS, COMPLEXITY
from services.auth import USERS, check_pw
from services.planner import make_plan, hhmm
from services.ups import plan_ups
from services.storage import save_state, load_state
from services.activity_log import L
from data.seed_data import S


def title(t):
    print("\n" + "=" * 8, t, "=" * 8)


title("1. HASH TABLE (Jaweria): login with hashed passwords")
print("accounts:", sorted(USERS.keys()), "| table size:", USERS.size)
print("jaweria / user123 ->", check_pw("jaweria", "user123"), "| wrong password ->", check_pw("jaweria", "nope"))
print("stored value is a salted hash, not the password:", USERS["jaweria"][0][:20] + "...")
t = HashTable(size=3)
for n in ["ali", "sara", "jaweria", "zunaira", "tariq", "admin"]:
    t[n] = n.upper()
print("6 keys in a table that started with 3 buckets -> now", t.size, "buckets; chain lengths:", t.chain_lengths())

title("2. LINKED LIST (Jaweria): timeline, favourites, activity log")
tl = LinkedList()
for start, name in [(10, "Study notes"), (6, "Charge laptop"), (8, "Iron clothes")]:
    tl.insert_sorted((start, name), key=lambda r: r[0])
print("timeline kept sorted while inserting:", tl.to_list())
L("demo started")
L("task added")
print("activity log (newest first):", S["log"].to_list())

title("3. MAX-HEAP (Jaweria): most urgent task, UPS priority, tickets")
h = MaxHeap()
for name, u in [("Iron clothes", 1), ("Charge laptop", 3), ("Study notes", 2), ("Submit assignment", 3)]:
    h.push(u, name)
print("tasks out of the heap:", h.drain())
print("tickets by severity:", TicketHeap([["FT", 3], ["MT", 1], ["PS", 5]]).drain())

title("4. QUEUE (Zunaira): inbox, oldest alert first")
q = LinkedQueue.from_list(S["inbox"].to_list())
q.enqueue("Announcement: maintenance tomorrow")
before = str(q)
first = q.dequeue()
print(before, "| dequeue ->", first, "| left:", len(q))

title("5. TWO STACKS (Zunaira): undo and redo")
undo, redo = Stack(), Stack()
for step in ["add Task A", "add Task B", "add Task C"]:
    undo.push(step)
redo.push(undo.pop())
print("undo one ->", "undo stack:", undo.to_list(), "| redo stack:", redo.to_list())
undo.push(redo.pop())
print("redo one ->", "undo stack:", undo.to_list(), "| redo stack:", redo.to_list())

title("6. ALL 7 SORTS (Zunaira): same data, time taken")
random.seed(7)
data = [random.randint(0, 999) for _ in range(1500)]
for name, fn in SORTS:
    s = time.perf_counter(); out = fn(data); ms = (time.perf_counter() - s) * 1000
    print(f"{name:10s} {ms:8.2f} ms   {COMPLEXITY[name]:30s} correct: {out == sorted(data)}")

title("7. PLANNING ENGINE (Zunaira): tasks into power windows")
plan, wait = make_plan("JT", S["tasks"])
for a, b, tk in plan:
    print(f"{hhmm(a)} - {hhmm(b)}   {tk['n']:20s} urgency {tk['u']}  {'needs power' if tk['p'] else 'no power needed'}")
print("did not fit (waiting queue):", [tk["n"] for tk in wait])

title("8. UPS PLANNER (Jaweria): 200 Wh battery, 2 h outage")
for name, w, keep, _ in plan_ups(200, 2):
    print(f"{name:14s} {w:4d} W   {'KEEP ON' if keep else 'turn off'}")

title("9. FILE STORAGE (Jaweria): save, backup, restore")
path = os.path.join(tempfile.gettempdir(), "powerplan_demo.json")
print("saved:", save_state(path)); S["inbox"].enqueue("temporary alert")
print("loaded back:", load_state(path), "| inbox size after restore:", len(S["inbox"]))
os.remove(path)
