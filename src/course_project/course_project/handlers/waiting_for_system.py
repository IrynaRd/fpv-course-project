from typing import TYPE_CHECKING
from ..flight_state import FlightState
from .handler import FlightStateHandler

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class WaitingForSystemHandler(FlightStateHandler):
    def handle(self, node: "MissionManagerNode") -> None:
        ready = (
            node.status is not None
            and node.odometry is not None
            and node.services_ready()
            and node.count_publishers('/scan') > 0
            and node.count_publishers('/map') > 0
            and node.current_position() is not None
        )
        if ready:
            node.get_logger().info('ArduPilot, services, LiDAR, map and TF are ready')
            node.state = FlightState.PREARM_CHECK