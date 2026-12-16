from ..mission.waypoints import Route
from typing import TYPE_CHECKING
from ..flight_state import FlightState
from .handler import FlightStateHandler

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class HoveringHandler(FlightStateHandler):
    def handle(self, node: "MissionManagerNode") -> None:
        if node.status is None or not node.status.armed:
            node.fail("Drone disarmed unexpectedly during flight")
            return
        if node.now() - node.hover_started_at < node.hover_duration:
            return

        start = node.current_position()
        if start is None:
            return

        node.route = Route(start, node.waypoints_dx, node.waypoints_dy)
        node.segment_started_at = node.now()
        node.report('route_created', start=start, points=node.route.points)
        node.state = FlightState.FLYING_TO_TARGET