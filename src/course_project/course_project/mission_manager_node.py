import json
from ardupilot_msgs.msg import Status
from ardupilot_msgs.srv import ArmMotors, ModeSwitch, Takeoff
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Bool, String
from std_srvs.srv import Trigger
from .utils.tf_position import TFPositionProvider
from .flight_state import FlightState
from .handlers import HANDLERS

AIRBORNE = (FlightState.TAKING_OFF, FlightState.HOVERING, FlightState.FLYING_TO_TARGET)


class MissionManagerNode(Node):
    GUIDED_MODE = 4
    LAND_MODE = 9

    def __init__(self):
        super().__init__('mission_manager')
        self._declare_parameters()

        self.state = FlightState.WAITING_FOR_SYSTEM
        self.request_in_progress = False
        self.status = None
        self.odometry = None
        self.takeoff_command_sent = False
        self.hover_started_at = None
        self.mission_started_at = None
        self.segment_started_at = None
        self.no_path_since = None
        self.state_entered_at = None
        self.previous_state = None
        self.route = None
        self.success = True
        self._handlers = HANDLERS
        self.pose_provider = TFPositionProvider(self)

        self.status_subscription = self.create_subscription(
            Status,
            "/ap/v1/status",
            self.status_callback,
            10,
        )

        self.odometry_subscription = self.create_subscription(
            Odometry,
            "/odometry",
            self.odometry_callback,
            qos_profile_sensor_data,
        )

        self.path_subscription = self.create_subscription(
            Path,
            "/planner/path",
            self.path_callback,
            10,
        )

        self.alarm_subscription = self.create_subscription(
            String,
            "/safety/alarm",
            self.alarm_callback,
            10,
        )

        self.goal_publisher = self.create_publisher(
            PoseStamped,
            "/mission/goal",
            10,
        )

        self.follow_publisher = self.create_publisher(
            Bool,
            "/mission/follow_enabled",
            10,
        )

        self.state_publisher = self.create_publisher(
            String,
            "/mission/state",
            10,
        )

        self.event_publisher = self.create_publisher(
            String,
            "/mission/events",
            10,
        )

        self.prearm_client = self.create_client(
            Trigger,
            "/ap/v1/prearm_check",
        )

        self.mode_client = self.create_client(
            ModeSwitch,
            "/ap/v1/mode_switch",
        )

        self.arm_client = self.create_client(
            ArmMotors,
            "/ap/v1/arm_motors",
        )

        self.takeoff_client = self.create_client(
            Takeoff,
            "/ap/v1/experimental/takeoff",
        )
        self.create_timer(0.2, self.control_loop)
        self.get_logger().info('Mission manager started')

    def _declare_parameters(self):
        def param(name, default):
            return self.declare_parameter(name, default).value

        self.takeoff_altitude = param('takeoff_altitude', 1.0)
        self.altitude_tolerance = param('altitude_tolerance', 0.3)
        self.hover_duration = param('hover_duration', 3.0)
        self.goal_tolerance = param('goal_tolerance', 0.20)
        self.startup_timeout = param('startup_timeout', 60.0)
        self.takeoff_timeout = param('takeoff_timeout', 30.0)
        self.segment_timeout = param('segment_timeout', 90.0)
        self.no_path_timeout = param('no_path_timeout', 15.0)
        self.mission_timeout = param('mission_timeout', 600.0)
        self.waypoints_dx = list(param('waypoints_dx', [5.2, 7.8, 8.2, 5.8, 4.9]))
        self.waypoints_dy = list(param('waypoints_dy', [-0.1, 0.8, -0.4, -1.1, 0.2]))

    
    def status_callback(self, message):
        self.status = message

    def odometry_callback(self, message):
        self.odometry = message

    def path_callback(self, message):
        if message.poses:
            self.no_path_since = None
        elif self.no_path_since is None:
            self.no_path_since = self.now()

    def alarm_callback(self, message):
        if self.state in AIRBORNE:
            self.abort(message.data)

    def now(self):
        return self.get_clock().now().nanoseconds / 1e9

    def services_ready(self):
        return all(client.service_is_ready() for client in (
            self.prearm_client, self.mode_client,
            self.arm_client, self.takeoff_client))

    def current_position(self):
        pose = self.pose_provider.pose()
        return None if pose is None else (pose[0], pose[1])

    def publish_goal(self, point):
        message = PoseStamped()
        message.header.frame_id = 'map'
        message.header.stamp = self.get_clock().now().to_msg()
        message.pose.position.x = float(point[0])
        message.pose.position.y = float(point[1])
        self.goal_publisher.publish(message)

    def set_follow(self, enabled):
        self.follow_publisher.publish(Bool(data=enabled))

    def report(self, event, **details):
        text = json.dumps({'event': event, 'time': self.now(), **details})
        self.event_publisher.publish(String(data=text))
        self.get_logger().info(text)

    def call_mode_switch(self, mode, callback):
        self.request_in_progress = True
        request = ModeSwitch.Request()
        request.mode = mode
        future = self.mode_client.call_async(request)
        future.add_done_callback(callback)
        self.get_logger().info(f'Requesting flight mode {mode}')

    def abort(self, reason):
        self.success = False
        self.set_follow(False)
        self.report('abort', reason=reason)
        self.state = FlightState.LANDING

    def fail(self, message):
        self.get_logger().error(message)
        if self.state in AIRBORNE:
            self.abort(message)
        else:
            self.success = False
            self.report('error', reason=message)
            self.state = FlightState.ERROR

    def control_loop(self):
        if self.state != self.previous_state:
            self.previous_state = self.state
            self.state_entered_at = self.now()
        self.state_publisher.publish(String(data=self.state.name))
        self._check_timeouts()
        handler = self._handlers.get(self.state)
        if handler is not None:
            handler.handle(self)

    def _check_timeouts(self):
        in_state = self.now() - self.state_entered_at
        if self.state.value <= FlightState.ARMING.value and in_state > self.startup_timeout:
            self.fail(f'Startup timeout in {self.state.name}')
        elif self.state == FlightState.TAKING_OFF and in_state > self.takeoff_timeout:
            self.fail('Takeoff timeout')
        elif (self.state == FlightState.FLYING_TO_TARGET
                and self.now() - self.mission_started_at > self.mission_timeout):
            self.fail('Mission timeout')