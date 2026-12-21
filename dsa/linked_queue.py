"""Queue (FIFO) using linked nodes (own implementation).

Used for: inbox alerts (oldest first), announcements, tasks that did not fit in any window.
enqueue / dequeue / peek = O(1).
"""


class _Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def enqueue(self, value):
        node = _Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def dequeue(self):
        if self.head is None:
            return None
        v = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return v

    def peek(self):
        return self.head.value if self.head else None

    def is_empty(self):
        return self.size == 0

    def clear(self):
        self.head = self.tail = None
        self.size = 0

    def to_list(self):
        out, node = [], self.head
        while node:
            out.append(node.value)
            node = node.next
        return out

    @classmethod
    def from_list(cls, items):
        q = cls()
        for x in items:
            q.enqueue(x)
        return q

    def __iter__(self):
        return iter(self.to_list())

    def __len__(self):
        return self.size

    def __bool__(self):
        return self.size > 0

    def __repr__(self):
        return "Queue(front -> " + ", ".join(str(x) for x in self) + ")"


if __name__ == "__main__":
    q = LinkedQueue()
    for m in ["a", "b", "c"]:
        q.enqueue(m)
    print(q.dequeue(), q.peek(), len(q), q)
