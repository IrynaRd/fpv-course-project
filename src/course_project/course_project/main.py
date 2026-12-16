#!/usr/bin/env python3
import rclpy
import time
from .flight_state import FlightState
from .mission_manager_node import MissionManagerNode

def main(args=None):
    rclpy.init(args=args)
    node = MissionManagerNode()
    try:
        while rclpy.ok() and node.state != FlightState.FINISHED and node.state != FlightState.ERROR:
            rclpy.spin_once(node, timeout_sec=0.2)
        time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.set_follow(False)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()