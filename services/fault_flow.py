"""Fault to ticket to alert: ticket max-heap."""

from dsa.heap import TicketHeap
from data.seed_data import S


def top_ticket():
    """The most severe open ticket (top of the ticket max-heap), or None."""
    return TicketHeap(S["tix"]).peek()


def ticket_queue():
    """All open tickets, most severe first (drained from the ticket max-heap)."""
    return TicketHeap(S["tix"]).drain()
