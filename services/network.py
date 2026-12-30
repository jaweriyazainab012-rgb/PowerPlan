"""Feeder network: shortest routes, cable layouts and the fault check, on our own graph classes."""

from dsa.graph import Graph
from dsa.dijkstra import dijkstra as _dijkstra, shortest_path
from dsa.kruskal import kruskal as _kruskal
from dsa.prim import prim as _prim
from data.seed_data import AREAS, EDGES, OUT, S
from services.planner import has_power, hhmm


def network(edges=None):
    """The feeder network as an undirected weighted graph (areas = vertices, cables = edges)."""
    return Graph.from_edges(list(AREAS), EDGES if edges is None else edges)


def dijkstra(src):
    """Km from src to every area, and the step before each area."""
    return _dijkstra(network(), src)


def route(s, g):
    """(areas on the shortest way from s to g, km)."""
    return shortest_path(network(), s, g)


def kruskal():
    """Cheapest cable layout joining every area (Kruskal + union-find): (set of cables, total km)."""
    return _kruskal(list(AREAS), EDGES)


def prim():
    """Same job with Prim's algorithm. The total km must match Kruskal's."""
    return _prim(network())


def fault_areas():
    """Areas in a suspected feeder fault: reported areas that touch each other in groups of 3 or more (BFS)."""
    bad = set()
    for comp in network().components(S["reports"]):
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
    return network(edges).is_connected()
