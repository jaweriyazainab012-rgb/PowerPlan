"""Stack (LIFO) built from linked nodes, plus an undo/redo manager.

PowerPlan uses TWO stacks for undo and redo:

    do something     -> push on the UNDO stack, clear the REDO stack
    undo             -> pop UNDO, push on REDO
    redo             -> pop REDO, push on UNDO
"""


class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data, nxt=None):
        self.data = data
        self.next = nxt


class Stack:
    def __init__(self):
        self._top = None
        self._size = 0

    def push(self, item):
        """Put item on top. O(1)."""
        self._top = _Node(item, self._top)
        self._size += 1

    def pop(self):
        """Remove and return the top item. O(1)."""
        if self._top is None:
            raise IndexError("pop from empty stack")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.data

    def peek(self):
        """Look at the top item without removing it."""
        if self._top is None:
            raise IndexError("peek from empty stack")
        return self._top.data

    def is_empty(self):
        return self._size == 0

    def clear(self):
        self._top = None
        self._size = 0

    def to_list(self):
        """Top-to-bottom copy as a Python list."""
        return list(self)

    def __len__(self):
        return self._size

    def __bool__(self):
        return self._size > 0

    def __iter__(self):
        cur = self._top
        while cur is not None:
            yield cur.data
            cur = cur.next

    def __repr__(self):
        return "Stack(top -> " + " -> ".join(repr(x) for x in self) + ")"


class UndoRedoManager:
    """Undo / redo using two stacks.

    The manager only remembers actions. The screen decides what an action
    means. An action can be anything, e.g. a dict like:
        {"type": "add_task", "task": task}
    Typical use in a screen:
        manager.record({"type": "add_task", "task": t})
        ...
        action = manager.undo()      # returns the action to reverse (or None)
        action = manager.redo()      # returns the action to re-apply (or None)
    """

    def __init__(self):
        self._undo = Stack()
        self._redo = Stack()

    def record(self, action):
        """Call after the user does something new."""
        self._undo.push(action)
        self._redo.clear()          # a new action ends the redo history

    def undo(self):
        if self._undo.is_empty():
            return None
        action = self._undo.pop()
        self._redo.push(action)
        return action

    def redo(self):
        if self._redo.is_empty():
            return None
        action = self._redo.pop()
        self._undo.push(action)
        return action

    def can_undo(self):
        return not self._undo.is_empty()

    def can_redo(self):
        return not self._redo.is_empty()

    def clear(self):
        self._undo.clear()
        self._redo.clear()