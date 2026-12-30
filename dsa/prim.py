"""Prim's minimum spanning tree (own implementation) using our min-heap.

Used for: the cable planner, to compare with Kruskal (both must give the same total km).
Start at one area. Keep growing the tree with the cheapest cable that reaches a new area.
O(E log V). Prim grows one tree from a start; Kruskal joins many small trees together.
"""

from dsa.heap import MinHeap


def prim(graph, start=None):
    """Returns (set of chosen edges as frozenset({a, b}), total km) for the part of the graph reachable from start."""
    start = start if start is not None else graph.order[0]
    seen, chosen, total, n = {start}, set(), 0, 0
    heap = MinHeap()
    for v, w in graph.adj[start]:
        heap.push((w, n), (start, v, w))
        n += 1
    while heap:
        a, b, w = heap.pop()
        if b in seen:
            continue                                  # would close a loop
        seen.add(b)
        chosen.add(frozenset((a, b)))
        total += w
        for v, w2 in graph.adj[b]:
            if v not in seen:
                heap.push((w2, n), (b, v, w2))
                n += 1
    return chosen, total


if __name__ == "__main__":
    from dsa.graph import Graph
    g = Graph.from_edges("ABCD", [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5)])
    print(prim(g))
