"""Kruskal's minimum spanning tree (own implementation) with union-find.

Used for: the cable planner (cheapest set of cables that connects every area).
Sort edges by length. Take the shortest edge that does not close a loop. Union-find answers
"are these two areas already connected?" in almost O(1). Total: O(E log E).
"""


class UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]      # path compression: shortcut upwards
            x = self.parent[x]
        return x

    def union(self, a, b):
        """Join the two groups. False if they were already one group."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                                  # shorter tree hangs under the taller one
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def merge_sort_by(items, key):
    """Own stable merge sort (equal keys keep their order)."""
    if len(items) < 2:
        return items[:]
    left, right = merge_sort_by(items[:len(items) // 2], key), merge_sort_by(items[len(items) // 2:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]


def kruskal(vertices, edges):
    """Returns (set of chosen edges as frozenset({a, b}), total km)."""
    uf, chosen, total = UnionFind(vertices), set(), 0
    for a, b, w in merge_sort_by(list(edges), key=lambda e: e[2]):
        if uf.union(a, b):
            chosen.add(frozenset((a, b)))
            total += w
    return chosen, total


if __name__ == "__main__":
    es = [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5)]
    print(kruskal("ABCD", es))
