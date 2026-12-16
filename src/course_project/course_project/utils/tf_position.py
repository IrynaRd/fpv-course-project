import math
import rclpy
from tf2_ros import Buffer, TransformException, TransformListener

class TFPositionProvider:
    def __init__(self, node, map_frame='map', base_frame='base_link'):
        self.node = node
        self.map_frame = map_frame
        self.base_frame = base_frame
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, node)

    def pose(self):
        try:
            transform = self.buffer.lookup_transform(
                self.map_frame, self.base_frame, rclpy.time.Time())
        except TransformException:
            return None
        t = transform.transform.translation
        q = transform.transform.rotation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                         1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        return t.x, t.y, yaw

    def age(self):
        try:
            transform = self.buffer.lookup_transform(
                self.map_frame, self.base_frame, rclpy.time.Time())
        except TransformException:
            return None
        stamp = rclpy.time.Time.from_msg(transform.header.stamp)
        return (self.node.get_clock().now() - stamp).nanoseconds / 1e9