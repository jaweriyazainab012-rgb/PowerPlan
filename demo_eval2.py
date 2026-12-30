"""Evaluation 2 demo (no window needed):  python demo_eval2.py
Shows the trees working: BST, AVL tree, red-black tree, and where the app uses them."""
import copy
from dsa.bst import BST
from dsa.avl_tree import AVLTree
from dsa.red_black_tree import RedBlackTree
from data.seed_data import OUT
from services.schedules import slot_tree, overlapping_slot, add_slot, delete_slot
from services.directory import search_users, search_areas
from services.reminders import all_reminders
from services.home_journal import home_log, home_overlaps
from services.planner import hhmm


def title(t):
    print("\n" + "=" * 8, t, "=" * 8)


title("1. BST (Jaweria): user management and area directory")
print("usernames in alphabetical order (in-order walk):", search_users(""))
print("users starting with 't':", search_users("t"))
print("areas starting with 'g':", search_areas("g"), "| all areas by name:", search_areas(""))
b = BST()
for n in ["a", "b", "c", "d", "e", "f", "g"]:
    b.insert(n)
print("BST fed sorted keys has height", b.height(), "for 7 keys: it became a line. That is the BST weakness.")

title("2. AVL TREE (Jaweria): outage slots by start time")
avl, bst = AVLTree(), BST()
for start in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]:
    avl.insert(start, [start, start + 0.5])
    bst.insert(start)
print(f"14 slots inserted in time order: BST height {bst.height()}, AVL height {avl.height()}, rotations {avl.rotations}, balanced {avl.is_balanced()}")
before = copy.deepcopy(OUT["JT"])
print("Johar Town slots:", [f"{hhmm(a)}-{hhmm(b)}" for a, b in OUT["JT"]])
t = slot_tree("JT")
print("new slot 11:00-13:00 overlaps ->", overlapping_slot(t, 11, 13), "| new slot 13:00-14:00 overlaps ->", overlapping_slot(t, 13, 14))
print("add 13:00-14:00:", add_slot("JT", 13, 14), "-> slots:", [f"{hhmm(a)}-{hhmm(b)}" for a, b in OUT["JT"]])
print("add 10:30-11:30:", add_slot("JT", 10.5, 11.5), "(rejected, overlaps 10:00-12:00)")
delete_slot("JT", 13)
OUT["JT"][:] = before

title("3. RED-BLACK TREE (Zunaira): reminders and journal ordered by time")
rb = RedBlackTree()
for hour in [14.5, 9, 16, 6, 21, 12, 18.5, 7, 8, 10, 11]:
    rb.insert((hour, 0), hour)
print(f"11 reminders inserted in random order: in-order {[k[0] for k, _ in rb.inorder()]}")
print(f"valid red-black tree: {rb.is_valid()} | height {rb.height()} | rotations {rb.rotations}")
print("reminders for Johar Town today:", [(hhmm(r['t']), r['text'][:28]) for r in all_reminders("JT")])
print("home journal in time order (day, start, end):", [(e["d"], e["a"], e["b"]) for e in home_log()][:4], "...")
print("journal entry day -1, 11:00-11:30 overlaps?", home_overlaps(dict(d=-1, a=11, b=11.5)), "| day -1, 13:00-14:00 overlaps?", home_overlaps(dict(d=-1, a=13, b=14)))
