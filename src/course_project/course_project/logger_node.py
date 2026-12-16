import csv
import json
import math
import os
import time

from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String


class LoggerNode(Node):
    def __init__(self):
        super().__init__('mission_logger')

        def param(name, default):
            return self.declare_parameter(name, default).value

        self.output_dir = os.path.expanduser(param('output_dir', '~/course_project_logs'))
        self.experiment = param('experiment_name', 'smoothing_full')
        os.makedirs(self.output_dir, exist_ok=True)
        stamp = time.strftime('%Y%m%d_%H%M%S')
        self.events_path = os.path.join(self.output_dir, f'events_{stamp}.jsonl')

        self.position = None
        self.travelled = 0.0
        self.min_range = math.inf
        self.flying = False
        self.plans = []
        self.errors = []
        self.started_at = None

        self.events_subscription = self.create_subscription(
            String,
            "/mission/events",
            self.event_callback,
            10,
        )

        self.stats_subscription = self.create_subscription(
            String,
            "/planner/stats",
            self.stats_callback,
            10,
        )

        self.odometry_subscription = self.create_subscription(
            Odometry,
            "/odometry",
            self.odometry_callback,
            qos_profile_sensor_data,
        )

        self.scan_subscription = self.create_subscription(
            LaserScan,
            "/scan",
            self.scan_callback,
            qos_profile_sensor_data,
        )
    def write(self, record):
        with open(self.events_path, 'a', encoding='utf-8') as file:
            file.write(json.dumps(record) + '\n')

    def odometry_callback(self, message):
        point = (message.pose.pose.position.x, message.pose.pose.position.y)
        if self.flying and self.position is not None:
            self.travelled += math.dist(point, self.position)
        self.position = point

    def scan_callback(self, scan):
        if not self.flying:
            return
        valid = [r for r in scan.ranges
                 if math.isfinite(r) and scan.range_min <= r <= scan.range_max]
        self.min_range = min([self.min_range] + valid)

    def stats_callback(self, message):
        stats = json.loads(message.data)
        self.plans.append(stats)
        self.write({'event': 'plan', **stats})

    def event_callback(self, message):
        record = json.loads(message.data)
        self.write(record)
        if record['event'] == 'mission_start':
            self.flying = True
            self.started_at = record['time']
        elif record['event'] == 'waypoint_reached':
            self.errors.append(record['error'])
        elif record['event'] in ('mission_end', 'error'):
            self.save_summary(record)
            self.flying = False

    def save_summary(self, record):
        first = [p for p in self.plans if p['replans'] == 0]
        row = {
            'experiment': self.experiment,
            'success': record.get('success', False),
            'mission_time_s': round(record['time'] - (self.started_at or record['time']), 1),
            'planned_length_m': round(sum(p['planned_length'] for p in first), 2),
            'travelled_m': round(self.travelled, 2),
            'planning_ms': round(sum(p['planning_ms'] for p in self.plans), 1),
            'expanded_cells': sum(p['expanded'] for p in self.plans),
            'replans': len(self.plans) - len(first),
            'straight_moves': sum(p['straight_moves'] for p in first),
            'diagonal_moves': sum(p['diagonal_moves'] for p in first),
            'turns': sum(p['turns'] for p in first),
            'min_range_m': round(self.min_range, 2),
            'mean_error_m': round(sum(self.errors) / len(self.errors), 3) if self.errors else '',
            'max_error_m': max(self.errors, default=''),
        }
        path = os.path.join(self.output_dir, 'results.csv')
        new_file = not os.path.exists(path)
        with open(path, 'a', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=row.keys())
            if new_file:
                writer.writeheader()
            writer.writerow(row)
        self.get_logger().info(f'Results saved to {path}')


def main(args=None):
    rclpy.init(args=args)
    node = LoggerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()