"""Directed graph (own implementation): arrows only go one way.

Used for: power flow, Grid -> Feeder -> Area. If a feeder fails, everything reachable from it
by following the arrows loses power. Reachability uses DFS with our stack: O(V + E).
"""

from dsa.linked_list import LinkedList
from dsa.linked_queue import LinkedQueue
from dsa.stack import Stack


class DirectedGraph:
    def __init__(self):
        self.out = {}                       # vertex -> LinkedList of vertices it points to
        self.order = []

    def add_vertex(self, v):
        if v not in self.out:
            self.out[v] = LinkedList()
            self.order.append(v)

    def add_edge(self, a, b):
        """Arrow from a to b (a supplies b)."""
        self.add_vertex(a)
        self.add_vertex(b)
        self.out[a].append(b)

    def successors(self, v):
        return list(self.out[v])

    def reachable(self, start):
        """Everything downstream of start (not including start itself), found with DFS."""
        seen, st = set(), Stack()
        st.push(start)
        while st:
            u = st.pop()
            for v in self.out[u]:
                if v not in seen:
                    seen.add(v)
                    st.push(v)
        return seen

    def has_path(self, a, b):
        return b in self.reachable(a)

    def topological_order(self):
        """Order where every supplier comes before what it supplies (Kahn's algorithm, queue)."""
        indeg = {v: 0 for v in self.order}
        for v in self.order:
            for w in self.out[v]:
                indeg[w] += 1
        q, out = LinkedQueue(), []
        for v in self.order:
            if indeg[v] == 0:
                q.enqueue(v)
        while q:
            u = q.dequeue()
            out.append(u)
            for w in self.out[u]:
                indeg[w] -= 1
                if indeg[w] == 0:
                    q.enqueue(w)
        return out


if __name__ == "__main__":
    g = DirectedGraph()
    for f, areas in {"Feeder 1": ["JT", "WT"], "Feeder 2": ["FT", "PS"]}.items():
        g.add_edge("Grid", f)
        for a in areas:
            g.add_edge(f, a)
    print("Feeder 2 fails ->", sorted(g.reachable("Feeder 2")), "| order:", g.topological_order())
