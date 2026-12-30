"""Binary heaps (own implementation, array based).

MaxHeap  : most urgent task, UPS device priority, technician tickets by severity.
MinHeap  : smallest distance first (used later by Dijkstra).
push / pop = O(log n), peek = O(1).
Each entry is (priority, item). Priorities can be tuples, e.g. (urgency, -arrival_index),
so equal priorities come out in arrival order.
"""


class MaxHeap:
    def __init__(self):
        self.a = []

    def _before(self, x, y):
        """True if priority x must sit above priority y."""
        return x > y

    def push(self, priority, item):
        self.a.append((priority, item))
        i = len(self.a) - 1
        while i > 0:
            p = (i - 1) // 2
            if self._before(self.a[i][0], self.a[p][0]):
                self.a[i], self.a[p] = self.a[p], self.a[i]
                i = p
            else:
                break

    def peek(self):
        return self.a[0][1] if self.a else None

    def pop(self):
        if not self.a:
            return None
        top = self.a[0]
        last = self.a.pop()
        if self.a:
            self.a[0] = last
            i, n = 0, len(self.a)
            while True:
                l, r, best = 2 * i + 1, 2 * i + 2, i
                if l < n and self._before(self.a[l][0], self.a[best][0]):
                    best = l
                if r < n and self._before(self.a[r][0], self.a[best][0]):
                    best = r
                if best == i:
                    break
                self.a[i], self.a[best] = self.a[best], self.a[i]
                i = best
        return top[1]

    def is_empty(self):
        return not self.a

    def __len__(self):
        return len(self.a)

    def __bool__(self):
        return bool(self.a)

    def drain(self):
        """Pop everything: items from highest to lowest priority."""
        out = []
        while self.a:
            out.append(self.pop())
        return out


class MinHeap(MaxHeap):
    def _before(self, x, y):
        return x < y


class TicketHeap(MaxHeap):
    """Technician tickets [area, severity]: highest severity first, older ticket first on a tie."""

    def __init__(self, tickets=()):
        super().__init__()
        self.count = 0
        for t in tickets:
            self.add(t)

    def add(self, ticket):
        self.push((ticket[1], -self.count), ticket)
        self.count += 1


if __name__ == "__main__":
    h = MaxHeap()
    for name, u in [("Iron clothes", 1), ("Charge laptop", 3), ("Study notes", 2)]:
        h.push(u, name)
    print(h.drain())
    t = TicketHeap([["FT", 3], ["MT", 1], ["PS", 3]])
    print(t.drain())
