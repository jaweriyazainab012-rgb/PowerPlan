"""Outage schedule: each area's slots live in an AVL tree ordered by start time."""

from dsa.avl_tree import AVLTree
from data.seed_data import OUT


def slot_tree(k):
    """AVL tree of one area's outage slots (key = start hour, value = [start, end])."""
    t = AVLTree()
    for a, b in OUT[k]:
        t.insert(a, [a, b])
    return t


def overlapping_slot(tree, a, b):
    """An existing slot that overlaps [a, b], or None. Only the two neighbours of a need checking."""
    f = tree.floor(a)                       # last slot that starts at or before a
    if f and f[1][1] > a:
        return f[1]
    c = tree.ceiling(a, strict=True)        # first slot that starts after a
    if c and c[0] < b:
        return c[1]
    return None


def _save(k, tree):
    OUT[k][:] = [list(v) for _, v in tree.inorder()]     # in-order walk = slots in time order


def add_slot(k, a, b):
    """Add an outage. False if it overlaps an existing one."""
    t = slot_tree(k)
    if overlapping_slot(t, a, b):
        return False
    t.insert(a, [a, b])
    _save(k, t)
    return True


def delete_slot(k, start):
    t = slot_tree(k)
    ok = t.delete(start)
    _save(k, t)
    return ok
