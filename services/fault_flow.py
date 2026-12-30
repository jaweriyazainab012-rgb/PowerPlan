"""Fault to ticket to alert: ticket max-heap."""

from dsa.directed_graph import DirectedGraph
from dsa.heap import TicketHeap
from data.seed_data import AREAS, FEEDER_OF, S
from services.network import fault_areas


def top_ticket():
    """The most severe open ticket (top of the ticket max-heap), or None."""
    return TicketHeap(S["tix"]).peek()


def ticket_queue():
    """All open tickets, most severe first (drained from the ticket max-heap)."""
    return TicketHeap(S["tix"]).drain()


def power_flow():
    """Directed graph of how power travels: Grid -> feeder -> area."""
    g = DirectedGraph()
    for area, feeder in FEEDER_OF.items():
        g.add_edge("Grid", feeder)
        g.add_edge(feeder, area)
    return g


def fault_report():
    """The suspected feeder and every area downstream of it, or None when there is no fault.
    Feeder = the one that supplies most of the areas in the fault; downstream = DFS along the arrows."""
    bad = fault_areas()
    if not bad:
        return None
    count = {}
    for k in bad:
        count[FEEDER_OF[k]] = count.get(FEEDER_OF[k], 0) + 1
    feeder = max(sorted(count), key=lambda f: count[f])
    down = power_flow().reachable(feeder)
    return dict(feeder=feeder, bad=bad, downstream=sorted(down, key=lambda k: AREAS[k][0]))
