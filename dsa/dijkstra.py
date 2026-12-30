"""Dijkstra's shortest path (own implementation) using our min-heap.

Used for: nearest area with power, and the technician's repair route.
Always settle the closest unsettled area next; then check whether going through it shortens
the way to its neighbours. O((V + E) log V). Needs non-negative weights.
"""

from dsa.heap import MinHeap

INF = 1e9


def dijkstra(graph, src):
    """Returns (dist, prev): km from src to every vertex (INF if unreachable) and the step before each vertex."""
    index = {v: i for i, v in enumerate(graph.order)}
    dist, prev, done = {v: INF for v in graph.order}, {}, set()
    dist[src] = 0
    heap = MinHeap()
    heap.push((0, index[src]), src)                   # tie on distance: earlier vertex first (repeatable results)
    while heap:
        u = heap.pop()
        if u in done:
            continue                                  # an older, longer entry for this vertex
        done.add(u)
        for v, w in graph.adj[u]:
            if dist[u] + w < dist[v]:
                dist[v], prev[v] = dist[u] + w, u
                heap.push((dist[v], index[v]), v)
    return dist, prev


def shortest_path(graph, src, goal):
    """(list of vertices from src to goal, total km)."""
    dist, prev = dijkstra(graph, src)
    path = [goal]
    while path[0] != src:
        path.insert(0, prev[path[0]])
    return path, dist[goal]


if __name__ == "__main__":
    from dsa.graph import Graph
    g = Graph.from_edges("ABCD", [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1)])
    print(dijkstra(g, "A")[0], shortest_path(g, "A", "D"))
