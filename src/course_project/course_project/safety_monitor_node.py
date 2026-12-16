import math

from nav_msgs.msg import OccupancyGrid, Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.executors import ExternalShutdownException
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool, Float64, String

from .safety.rules import is_critical, is_stale, min_distance_in_sector, obstacle_stop
from .utils.tf_position import TFPositionProvider


class SafetyMonitorNode(Node):
    def __init__(self):
        super().__init__('safety_monitor')

        def param(name, default):
            return self.declare_parameter(name, default).value

        self.stop_distance = param('stop_distance', 0.65)
        self.critical_distance = param('critical_distance', 0.55)
        if not 0.0 < self.critical_distance < self.stop_distance:
            raise ValueError('critical_distance must be in (0, stop_distance)')
        self.half_sector = math.radians(param('front_sector_deg', 60.0)) / 2
        self.timeouts = {
            'scan': param('scan_timeout', 2.0),
            'odometry': param('odom_timeout', 2.0),
            'map': param('map_timeout', 10.0),
            'tf': param('tf_timeout', 2.0),
        }
        self.last = dict.fromkeys(self.timeouts)
        self.direction = 0.0
        self.stopped = False
        self.critical = False
        self.range_checked = False
        self.tf_provider = TFPositionProvider(self)

        self.scan_subscription = self.create_subscription(
            LaserScan,
            "/scan",
            self.scan_callback,
            qos_profile_sensor_data,
        )

        self.odometry_subscription = self.create_subscription(
            Odometry,
            "/odometry",
            lambda _: self.seen("odometry"),
            qos_profile_sensor_data,
        )

        self.map_subscription = self.create_subscription(
            OccupancyGrid,
            "/map",
            lambda _: self.seen("map"),
            10,
        )

        self.direction_subscription = self.create_subscription(
            Float64,
            "/follower/direction",
            self.direction_callback,
            10,
        )

        self.stop_publisher = self.create_publisher(
            Bool,
            "/safety/stop",
            10,
        )

        self.alarm_publisher = self.create_publisher(
            String,
            "/safety/alarm",
            10,
        )

        self.create_timer(0.5, self.check_timeouts)

    def now(self):
        return self.get_clock().now().nanoseconds / 1e9

    def seen(self, name):
        self.last[name] = self.now()

    def direction_callback(self, message):
        self.direction = message.data

    def check_range_limits(self, range_min):
        if self.range_checked:
            return
        self.range_checked = True
        for name, value in (('stop_distance', self.stop_distance),
                            ('critical_distance', self.critical_distance)):
            if value <= range_min:
                self.get_logger().warning(
                    f'{name}={value} m is not above the LiDAR minimum range '
                    f'{range_min} m and can never trigger')

    def scan_callback(self, scan):
        self.seen('scan')
        self.check_range_limits(scan.range_min)
        closest = min_distance_in_sector(
            scan.ranges, scan.angle_min, scan.angle_increment, self.direction,
            self.half_sector, scan.range_min, scan.range_max)
        critical = is_critical(closest, self.critical_distance)
        if critical:
            if not self.critical:
                self.get_logger().error(f'Obstacle at {closest:.2f} m is critical')
            self.alarm_publisher.publish(
                String(data=f'Obstacle too close: {closest:.2f} m'))
        self.critical = critical
        stopped = obstacle_stop(closest, self.stopped, self.stop_distance)
        if stopped and not self.stopped:
            self.get_logger().warning(f'Obstacle at {closest:.2f} m, stop')
        self.stopped = stopped
        self.stop_publisher.publish(Bool(data=stopped))

    def check_timeouts(self):
        age = self.tf_provider.age()
        if age is not None:
            self.last['tf'] = self.now() - age
        for name, timeout in self.timeouts.items():
            if is_stale(self.last[name], self.now(), timeout):
                self.alarm_publisher.publish(String(data=f'No {name} data'))


def main(args=None):
    rclpy.init(args=args)
    node = SafetyMonitorNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()