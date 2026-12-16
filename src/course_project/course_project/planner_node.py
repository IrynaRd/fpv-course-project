import math
import time
import json
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String

from .utils.tf_position import TFPositionProvider
from .mission_logging.metrics import count_transitions, count_turns, path_length
from .planning.A_star import AStarPlanner
from .planning.grid import GridMap
from .planning.map_utils import (
    closest_segment, expand_to_include, nearest_free, path_is_blocked)
from .planning.smooth import smooth
from rclpy.executors import ExternalShutdownException

ALGORITHMS = {'A_star': AStarPlanner}


class PlannerNode(Node):
    def __init__(self):
        super().__init__('planner')

        def param(name, default):
            return self.declare_parameter(name, default).value

        algorithm = param('algorithm', 'A_star')
        weight = param('heuristic_weight', 1.0)
        unknown_cost = param('unknown_cost', 3.0)
        self.margin = param('safety_margin', 0.8)
        self.replan_margin = param('replan_margin', 0.4)
        self.threshold = param('occupied_threshold', 65)
        self.smoothing_mode = param('smoothing_mode', 'changes_cease')
        if self.margin < 0.3:
            raise ValueError('safety_margin must be >= 0.3 m')

        self.planner = ALGORITHMS[algorithm](weight, unknown_cost)
        self.pose_provider = TFPositionProvider(self)
        self.map_message = None
        self.goal = None
        self.path = []
        self.replans = 0
        self.stopped = False
        self.replan_requested = False

        self.map_subscription = self.create_subscription(
            OccupancyGrid,
            "/map",
            self.map_callback,
            10,
        )

        self.goal_subscription = self.create_subscription(
            PoseStamped,
            "/mission/goal",
            self.goal_callback,
            10,
        )

        self.stop_subscription = self.create_subscription(
            Bool,
            "/safety/stop",
            self.stop_callback,
            10,
        )

        self.path_publisher = self.create_publisher(
            Path,
            "/planner/path",
            10,
        )

        self.stats_publisher = self.create_publisher(
            String,
            "/planner/stats",
            10,
        )

        self.create_timer(1.0, self.update)

    def map_callback(self, message):
        self.map_message = message

    def goal_callback(self, message):
        goal = (message.pose.position.x, message.pose.position.y)
        if self.goal is None or math.dist(goal, self.goal) > 0.05:
            self.goal = goal
            self.path = []
            self.replans = 0
            self.replan_requested = False
            self.update()

    def stop_callback(self, message):
        if message.data and not self.stopped:
            self.replan_requested = True
        self.stopped = message.data

    def update(self):
        pose = self.pose_provider.pose()
        if self.map_message is None or self.goal is None or pose is None:
            return
        position = (pose[0], pose[1])
        grid = self._make_grid(position)

        if self.path:
            if not self._needs_replan(grid, position):
                self._publish_path()
                return
            self.replans += 1
            self.get_logger().warning('Replanning')
        self.replan_requested = False
        self._plan(grid, position)

    def _needs_replan(self, grid, position):
        if self.replan_requested:
            return True
        if len(self.path) < 2:
            return False
        index = closest_segment(self.path, position)
        remaining = [position] + self.path[index + 1:]
        return path_is_blocked(grid.inflate(self.replan_margin), remaining)

    def _make_grid(self, position):
        info = self.map_message.info
        grid = GridMap(
            self.map_message.data, info.width, info.height, info.resolution,
            info.origin.position.x, info.origin.position.y, self.threshold)
        return expand_to_include(grid, [position, self.goal])

    def _plan(self, grid, position):
        started = time.perf_counter()
        inflated = grid.inflate(self.margin)
        radius = int(self.margin / grid.resolution) + 2
        start = nearest_free(inflated, grid.world_to_cell(*position), radius)
        goal_cell = grid.world_to_cell(*self.goal)
        goal = nearest_free(inflated, goal_cell, radius)

        cells, expanded = [], 0
        if start is not None and goal is not None:
            result = self.planner.plan(inflated, start, goal)
            cells, expanded = result.path, result.expanded

        if not cells:
            self.path = []
            self._publish_path()
            self.get_logger().warning('No path to the goal')
            return

        points = [inflated.cell_to_world(cell) for cell in cells]
        points[0] = position
        if grid.inflate(self.replan_margin).is_traversable(goal_cell):
            if goal == goal_cell:
                points[-1] = self.goal
            else:
                self.get_logger().warning('Waypoint is closer to a wall than margin')
                points.append(self.goal)
        self.path = smooth(inflated, points, self.smoothing_mode)
        planning_ms = (time.perf_counter() - started) * 1000.0
        self._publish_path()

        straight, diagonal = count_transitions(cells)
        stats = {
            'planned_length': round(path_length(self.path), 3),
            'planning_ms': round(planning_ms, 1),
            'expanded': expanded,
            'replans': self.replans,
            'straight_moves': straight,
            'diagonal_moves': diagonal,
            'turns': count_turns(self.path),
            'goal': self.goal,
            'smoothing': self.smoothing_mode,
        }
        self.stats_publisher.publish(String(data=json.dumps(stats)))

    def _publish_path(self):
        message = Path()
        message.header.frame_id = 'map'
        message.header.stamp = self.get_clock().now().to_msg()
        for x, y in self.path:
            pose = PoseStamped()
            pose.header = message.header
            pose.pose.position.x = float(x)
            pose.pose.position.y = float(y)
            message.poses.append(pose)
        self.path_publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = PlannerNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()