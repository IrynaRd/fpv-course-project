from functools import partial
from typing import TYPE_CHECKING
from ardupilot_msgs.srv import Takeoff
from ..flight_state import FlightState
from .handler import FlightStateHandler

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class TakingOffHandler(FlightStateHandler):
    def handle(self, node: "MissionManagerNode") -> None:
        if node.request_in_progress:
            return

        if not node.takeoff_command_sent: 
            self.call_takeoff(node) 
            return

        if node.odometry is None:
            return

        altitude = node.odometry.pose.pose.position.z
        if node.takeoff_altitude - altitude <= node.altitude_tolerance:
            node.report('altitude_reached', altitude=round(altitude, 2))
            node.hover_started_at = node.now()
            node.state = FlightState.HOVERING
        

    def call_takeoff(self, node: "MissionManagerNode") -> None:
        node.takeoff_command_sent = True
        node.request_in_progress = True
        node.mission_started_at = node.now()
        node.report('mission_start')
        request = Takeoff.Request()
        request.alt = float(node.takeoff_altitude)
        future = node.takeoff_client.call_async(request)
        future.add_done_callback(partial(self.takeoff_callback, node))
        node.get_logger().info(
            f"Requesting takeoff to {node.takeoff_altitude:.1f} m"
        )

    def takeoff_callback(self, node: "MissionManagerNode", future) -> None:
        node.request_in_progress = False
        try:
            response = future.result()
        except Exception as error:
            node.fail(f"Takeoff service failed: {error}")
            return
        if not response.status:
            node.fail("ArduPilot rejected the takeoff request")
            return
        node.get_logger().info("Takeoff command accepted")