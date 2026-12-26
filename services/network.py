"""Feeder network: Dijkstra, BFS/DFS fault check, Kruskal cable layout."""

from data.seed_data import AREAS, EDGES, OUT, S
from services.planner import has_power, hhmm


def dijkstra(src):  # DSA: your own Dijkstra (min-heap)
    d, pv, done = {k: 1e9 for k in AREAS}, {}, set()
    d[src] = 0
    while True:
        u = min((k for k in d if k not in done), key=lambda k: d[k], default=None)
        if u is None or d[u] >= 1e9:
            break
        done.add(u)
        for a, b, w in EDGES:
            v = b if a == u else a if b == u else None
            if v and d[u] + w < d[v]:
                d[v], pv[v] = d[u] + w, u
    return d, pv


def route(s, g):
    d, pv = dijkstra(s)
    p = [g]
    while p[0] != s:
        p.insert(0, pv[p[0]])
    return p, d[g]


def kruskal():  # DSA: your own MST (union-find)
    par = {k: k for k in AREAS}

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    out, tot = set(), 0
    for a, b, w in sorted(EDGES, key=lambda e: e[2]):
        if f(a) != f(b):
            par[f(a)] = f(b)
            out.add(frozenset((a, b)))
            tot += w
    return out, tot


def fault_areas():  # DSA: BFS over neighbouring reports
    seen, bad = set(), set()
    for s in S["reports"]:
        if s in seen:
            continue
        comp, q = [], [s]
        seen.add(s)
        while q:
            u = q.pop(0)
            comp.append(u)
            for a, b, _ in EDGES:
                v = b if a == u else a if b == u else None
                if v and v in S["reports"] and v not in seen:
                    seen.add(v)
                    q.append(v)
        if len(comp) >= 3:
            bad |= set(comp)
    return bad


def area_status(k, t):
    """(has power, short text about what happens next)."""
    if has_power(k, t):
        nx = next((a for a, b in OUT[k] if a > t), None)
        return True, (f"Outage at {hhmm(nx)}" if nx is not None else "No more outages today")
    return False, f"Power back at {hhmm(next(b for a, b in OUT[k] if a <= t < b))}"


def connected(edges):
    """DFS over the feeder network: is every area still reachable?"""
    adj = {k: [] for k in AREAS}
    for a, b, _ in edges:
        adj[a].append(b)
        adj[b].append(a)
    start = next(iter(AREAS))
    seen, st = {start}, [start]
    while st:
        u = st.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
    return len(seen) == len(AREAS)
