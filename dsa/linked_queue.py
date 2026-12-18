"""Queue built from a singly linked list (FIFO).

Used in PowerPlan for:
  - tasks that did not fit in any time slot (waiting tasks)
  - the notification inbox
  - admin announcements
  - technician status updates

Both enqueue and dequeue are O(1) because we keep a pointer to the
head (front) and the tail (back).
"""


class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedQueue:
    def __init__(self):
        self._head = None   # front of the queue (next to leave)
        self._tail = None   # back of the queue (last to arrive)
        self._size = 0

    # ---- core operations -------------------------------------------------
    def enqueue(self, item):
        """Add item at the back. O(1)."""
        node = _Node(item)
        if self._tail is None:          # queue was empty
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        """Remove and return the front item. O(1)."""
        if self._head is None:
            raise IndexError("dequeue from empty queue")
        node = self._head
        self._head = node.next
        if self._head is None:          # queue became empty
            self._tail = None
        self._size -= 1
        return node.data

    def peek(self):
        """Look at the front item without removing it."""
        if self._head is None:
            raise IndexError("peek from empty queue")
        return self._head.data

    # ---- helpers ---------------------------------------------------------
    def is_empty(self):
        return self._size == 0

    def clear(self):
        self._head = self._tail = None
        self._size = 0

    def to_list(self):
        """Front-to-back copy as a normal Python list (for saving / UI)."""
        return list(self)

    @classmethod
    def from_list(cls, items):
        q = cls()
        for item in items:
            q.enqueue(item)
        return q

    def remove_where(self, predicate):
        """Remove every item for which predicate(item) is True.
        Returns how many were removed. O(n)."""
        removed = 0
        prev = None
        cur = self._head
        while cur is not None:
            if predicate(cur.data):
                removed += 1
                self._size -= 1
                if prev is None:
                    self._head = cur.next
                else:
                    prev.next = cur.next
                if cur is self._tail:
                    self._tail = prev
            else:
                prev = cur
            cur = cur.next
        return removed

    def __len__(self):
        return self._size

    def __bool__(self):
        return self._size > 0

    def __iter__(self):
        cur = self._head
        while cur is not None:
            yield cur.data
            cur = cur.next

    def __repr__(self):
        return "LinkedQueue(front -> " + " -> ".join(repr(x) for x in self) + ")"