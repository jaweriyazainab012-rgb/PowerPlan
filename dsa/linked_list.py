"""Singly linked list (own implementation).

Used for: daily timeline, favourite areas + recently viewed areas, activity log.
prepend / append at the end (tail pointer) = O(1).  search / remove = O(n).
It supports len(), iteration, `in`, indexing and slicing so screens can use it like a list.
"""


class _Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def prepend(self, value):
        self.head = _Node(value, self.head)
        if self.tail is None:
            self.tail = self.head
        self.size += 1

    def append(self, value):
        node = _Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def insert_sorted(self, value, key=lambda x: x):
        """Insert one item into an already sorted list (insertion-sort step).
        Equal keys keep their arrival order."""
        k = key(value)
        if self.head is None or k < key(self.head.value):
            self.prepend(value)
            return
        node = self.head
        while node.next and key(node.next.value) <= k:
            node = node.next
        node.next = _Node(value, node.next)
        if node is self.tail:
            self.tail = node.next
        self.size += 1

    def remove(self, value):
        """Remove the first node holding value. True if something was removed."""
        node, prev = self.head, None
        while node:
            if node.value == value:
                if prev:
                    prev.next = node.next
                else:
                    self.head = node.next
                if node is self.tail:
                    self.tail = prev
                self.size -= 1
                return True
            prev, node = node, node.next
        return False

    def trim(self, n):
        """Keep only the first n items."""
        if self.size <= n:
            return
        if n <= 0:
            self.clear()
            return
        node = self.head
        for _ in range(n - 1):
            node = node.next
        node.next = None
        self.tail = node
        self.size = n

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
        ll = cls()
        for x in items:
            ll.append(x)
        return ll

    def __iter__(self):
        node = self.head
        while node:
            yield node.value
            node = node.next

    def __reversed__(self):
        return iter(self.to_list()[::-1])

    def __len__(self):
        return self.size

    def __bool__(self):
        return self.size > 0

    def __contains__(self, value):
        node = self.head
        while node:
            if node.value == value:
                return True
            node = node.next
        return False

    def __getitem__(self, i):
        return self.to_list()[i]

    def __repr__(self):
        return "LinkedList(" + " -> ".join(str(x) for x in self) + ")"


if __name__ == "__main__":
    ll = LinkedList.from_list([3, 1])
    ll.prepend(0)
    ll.insert_sorted(2, key=lambda x: x)
    print(ll, len(ll), 2 in ll, ll.remove(1), ll[:2])
