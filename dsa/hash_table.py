"""Hash table with chaining (own implementation, no dict inside).

Each bucket is a chain of linked nodes. Two keys that land in the same bucket
sit in the same chain. The table doubles its size when it gets too full, so
chains stay short.
Average: put / get / remove = O(1).  Worst case (all keys in one chain) = O(n).
It also behaves like a dict (items, keys, [], in, len), so screens can use it directly.
"""


class _Node:
    def __init__(self, key, value, next=None):
        self.key = key
        self.value = value
        self.next = next


class HashTable:
    def __init__(self, size=11):
        self.size = size
        self.buckets = [None] * size
        self.count = 0

    # ---- hashing ----
    def _hash(self, key, size=None):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % (size or self.size)
        return h

    def _resize(self):
        new_size = self.size * 2 + 1
        new_buckets = [None] * new_size
        for node in self._nodes():
            i = self._hash(node.key, new_size)
            new_buckets[i] = _Node(node.key, node.value, new_buckets[i])
        self.buckets, self.size = new_buckets, new_size

    def _nodes(self):
        for head in self.buckets:
            node = head
            while node:
                yield node
                node = node.next

    # ---- main operations ----
    def put(self, key, value):
        i = self._hash(key)
        node = self.buckets[i]
        while node:
            if node.key == key:
                node.value = value          # key exists: replace value
                return
            node = node.next
        self.buckets[i] = _Node(key, value, self.buckets[i])   # new node at chain front
        self.count += 1
        if self.count > 0.75 * self.size:
            self._resize()

    def get(self, key, default=None):
        node = self.buckets[self._hash(key)]
        while node:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def remove(self, key):
        i = self._hash(key)
        node, prev = self.buckets[i], None
        while node:
            if node.key == key:
                if prev:
                    prev.next = node.next
                else:
                    self.buckets[i] = node.next
                self.count -= 1
                return True
            prev, node = node, node.next
        return False

    def chain_lengths(self):
        """Length of every bucket chain (used in the demo to show collisions)."""
        out = []
        for head in self.buckets:
            n, node = 0, head
            while node:
                n += 1
                node = node.next
            out.append(n)
        return out

    # ---- dict-like helpers so the UI code stays simple ----
    _MISSING = object()

    def __contains__(self, key):
        return self.get(key, self._MISSING) is not self._MISSING

    def __getitem__(self, key):
        v = self.get(key, self._MISSING)
        if v is self._MISSING:
            raise KeyError(key)
        return v

    def __setitem__(self, key, value):
        self.put(key, value)

    def __delitem__(self, key):
        if not self.remove(key):
            raise KeyError(key)

    def pop(self, key, *default):
        v = self.get(key, self._MISSING)
        if v is self._MISSING:
            if default:
                return default[0]
            raise KeyError(key)
        self.remove(key)
        return v

    def __len__(self):
        return self.count

    def __iter__(self):
        return iter([n.key for n in self._nodes()])

    def keys(self):
        return [n.key for n in self._nodes()]

    def values(self):
        return [n.value for n in self._nodes()]

    def items(self):
        return [(n.key, n.value) for n in self._nodes()]

    def clear(self):
        self.buckets, self.count = [None] * self.size, 0

    def update(self, other):
        pairs = other.items() if hasattr(other, "items") else other
        for k, v in pairs:
            self.put(k, v)

    @classmethod
    def from_pairs(cls, pairs):
        t = cls()
        t.update(pairs)
        return t


if __name__ == "__main__":
    t = HashTable(size=3)
    for name in ["ali", "sara", "jaweria", "zunaira"]:
        t[name] = name.upper()
    print(t["sara"], t.remove("ali"), t.get("ali"), len(t), t.chain_lengths())
