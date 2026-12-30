"""Undirected weighted graph (own implementation) with BFS and DFS.

Used for: the feeder network. Vertices are areas, edges are cables with a length in km.
Stored as adjacency lists: each area keeps a linked list of (neighbour, km).
BFS (queue) and DFS (stack) both visit every vertex and edge once: O(V + E).
"""

from dsa.linked_list import LinkedList
from dsa.linked_queue import LinkedQueue
from dsa.stack import Stack


class Graph:
    def __init__(self, vertices=()):
        self.adj = {}                       # vertex -> LinkedList of (neighbour, weight)
        self.order = []                     # vertices in the order they were added (keeps results repeatable)
        for v in vertices:
            self.add_vertex(v)

    def add_vertex(self, v):
        if v not in self.adj:
            self.adj[v] = LinkedList()
            self.order.append(v)

    def add_edge(self, a, b, w=1):
        self.add_vertex(a)
        self.add_vertex(b)
        self.adj[a].append((b, w))
        self.adj[b].append((a, w))

    @classmethod
    def from_edges(cls, vertices, edges):
        g = cls(vertices)
        for a, b, w in edges:
            g.add_edge(a, b, w)
        return g

    def neighbours(self, v):
        return list(self.adj[v])

    def edges(self):
        """Every edge once, as (a, b, weight)."""
        out, seen = [], set()
        for a in self.order:
            for b, w in self.adj[a]:
                if (b, a) not in seen:
                    seen.add((a, b))
                    out.append((a, b, w))
        return out

    def bfs(self, start, allowed=None):
        """Visit order, level by level (queue). `allowed` limits the walk to a set of vertices."""
        seen, out, q = {start}, [], LinkedQueue()
        q.enqueue(start)
        while q:
            u = q.dequeue()
            out.append(u)
            for v, _ in self.adj[u]:
                if v not in seen and (allowed is None or v in allowed):
                    seen.add(v)
                    q.enqueue(v)
        return out

    def dfs(self, start):
        """Visit order, as deep as possible first (stack)."""
        seen, out, st = set(), [], Stack()
        st.push(start)
        while st:
            u = st.pop()
            if u in seen:
                continue
            seen.add(u)
            out.append(u)
            for v, _ in reversed(self.neighbours(u)):
                if v not in seen:
                    st.push(v)
        return out

    def components(self, allowed):
        """Groups of connected vertices among `allowed` only (BFS from each unvisited one)."""
        seen, groups = set(), []
        for s in self.order:
            if s in allowed and s not in seen:
                comp = self.bfs(s, allowed)
                seen.update(comp)
                groups.append(comp)
        return groups

    def is_connected(self):
        """True if DFS from one vertex reaches every vertex."""
        return not self.order or len(self.dfs(self.order[0])) == len(self.order)


if __name__ == "__main__":
    g = Graph.from_edges("ABCDE", [("A", "B", 2), ("A", "C", 1), ("B", "D", 4), ("C", "D", 1)])
    print("BFS from A:", g.bfs("A"), "| DFS from A:", g.dfs("A"), "| connected:", g.is_connected())
    print("components among A,B,E:", g.components({"A", "B", "E"}))
