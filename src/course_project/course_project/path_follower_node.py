import math
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Path
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float64
from .utils.geometry import distance, heading
from .utils.tf_position import TFPositionProvider
from .control.velocity import approach_speed, velocity_vector
from .mission_logging.metrics import path_length
from rclpy.executors import ExternalShutdownException

class PathFollowerNode(Node):
    def __init__(self):
        super().__init__('path_follower')

        def param(name, default):
            return self.declare_parameter(name, default).value

        self.max_speed = param('max_speed', 0.7)
        self.min_speed = param('min_speed', 0.15)
        self.slowdown_distance = param('slowdown_distance', 1.0)
        self.point_tolerance = param('path_point_tolerance', 0.4)
        self.frame_id = param('cmd_frame_id', 'map')
        self.frame_offset = math.radians(param('cmd_yaw_offset_deg', 0.0))
        rate = param('control_rate', 10.0)
        topic = param('cmd_vel_topic', '/ap/v1/cmd_vel')
        if not 0.3 <= self.max_speed <= 1.0:
            raise ValueError('max_speed must be in 0.3..1.0 m/s')

        self.pose_provider = TFPositionProvider(self)
        self.points = []
        self.index = 0
        self.enabled = False
        self.blocked = False

        self.path_subscription = self.create_subscription(
            Path,
            "/planner/path",
            self.path_callback,
            10,
        )

        self.follow_subscription = self.create_subscription(
            Bool,
            "/mission/follow_enabled",
            self.enable_callback,
            10,
        )

        self.stop_subscription = self.create_subscription(
            Bool,
            "/safety/stop",
            self.stop_callback,
            10,
        )

        self.velocity_publisher = self.create_publisher(
            TwistStamped,
            topic,
            10,
        )

        self.direction_publisher = self.create_publisher(
            Float64,
            "/follower/direction",
            10,
        )

        self.create_timer(1.0 / rate, self.control_loop)

    def path_callback(self, message):
        points = [(p.pose.position.x, p.pose.position.y) for p in message.poses]
        if points != self.points:
            self.points = points
            self.index = 1 if len(points) > 1 else 0

    def enable_callback(self, message):
        if self.enabled and not message.data:
            self.send_velocity(0.0, 0.0)
        self.enabled = message.data

    def stop_callback(self, message):
        self.blocked = message.data

    def control_loop(self):
        if not self.enabled:
            return
        pose = self.pose_provider.pose()
        if pose is None or not self.points:
            self.send_velocity(0.0, 0.0)
            return
        position = (pose[0], pose[1])

        while (self.index < len(self.points) - 1
               and distance(position, self.points[self.index]) <= self.point_tolerance):
            self.index += 1
        target = self.points[self.index]
        direction = heading(position, target)
        self.direction_publisher.publish(Float64(data=direction - pose[2]))

        if self.blocked:
            self.send_velocity(0.0, 0.0)
            return
        remaining = distance(position, target) + path_length(self.points[self.index:])
        speed = approach_speed(
            remaining, self.max_speed, self.min_speed, self.slowdown_distance)
        self.send_velocity(*velocity_vector(speed, direction, self.frame_offset))

    def send_velocity(self, vx, vy):
        message = TwistStamped()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = self.frame_id
        message.twist.linear.x = float(vx)
        message.twist.linear.y = float(vy)
        self.velocity_publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = PathFollowerNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()