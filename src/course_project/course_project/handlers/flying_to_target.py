from typing import TYPE_CHECKING
from .handler import FlightStateHandler
from ..flight_state import FlightState
from ..utils.geometry import distance

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class FlyingToTargetHandler(FlightStateHandler):
    def handle(self, node: "MissionManagerNode") -> None:
        if node.status is None or not node.status.armed:
            node.fail('Drone disarmed unexpectedly during flight')
            return

        position = node.current_position()
        if position is None:
            node.fail('TF lost')
            return

        if node.no_path_since is not None:
            if node.now() - node.no_path_since > node.no_path_timeout:
                node.fail('No path to the waypoint')
                return

        if node.now() - node.segment_started_at > node.segment_timeout:
            node.fail('Segment timeout')
            return

        target = node.route.current
        error = distance(position, target)
        if error <= node.goal_tolerance:
            self.switch_waypoint(node, position, error)
            return

        node.publish_goal(target)
        node.set_follow(True)

    def switch_waypoint(self, node, position, error) -> None:
        node.set_follow(False)
        node.report('waypoint_reached', number=node.route.index + 1,
                    target=node.route.current, actual=position, error=round(error, 3))
        node.route.advance()
        node.segment_started_at = node.now()
        node.no_path_since = None
        if node.route.current is None:
            node.state = FlightState.LANDING