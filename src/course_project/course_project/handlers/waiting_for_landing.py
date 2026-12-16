from typing import TYPE_CHECKING
from ..flight_state import FlightState
from .handler import FlightStateHandler

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class WaitingForLandingHandler(FlightStateHandler):
    def handle(self, node: "MissionManagerNode") -> None:
        if node.status is None or node.status.flying:
            return
        node.report('mission_end', success=node.success)
        node.state = FlightState.FINISHED