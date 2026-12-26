"""Fault Dashboard screen."""

from ui.technician.fault_map import FaultMap


class FaultDashboard(FaultMap):
    """Admin version of the fault map: click an area to add or remove a report, then confirm the fault."""

    def __init__(self, app):
        super().__init__(app, True, "Fault dashboard", "Click an area on the map to add or remove a report")
