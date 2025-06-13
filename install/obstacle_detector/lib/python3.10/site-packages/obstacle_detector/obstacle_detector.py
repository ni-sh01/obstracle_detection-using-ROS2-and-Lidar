import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool


class ObstacleDetector(Node):
    def __init__(self, log_capture=None):
        super().__init__('obstacle_detector')

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=5
        )


        # Subscribers
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile
        )

        # Publishers
        self.obstacle_detector_publisher = self.create_publisher(Bool, '/obstacle_detected', qos_profile)
        self.masked_scan_publisher = self.create_publisher(LaserScan, '/masked_scan', qos_profile)

        self.logger = log_capture or self.get_logger()
        self.logger.info("Obstacle Detector Node has started.")

    def scan_callback(self, msg):
        ranges = msg.ranges

        try:
            angle_min = msg.angle_min
            angle_increment = msg.angle_increment
            index_min = math.ceil((math.radians(-100) - angle_min) / angle_increment)
            index_max = math.floor((math.radians(-30) - angle_min) / angle_increment)

            masked_ranges = [float('inf')] * len(ranges)
            obstacle_detected = False
            closest_distance = float('inf')
            closest_angle = None

            for i in range(index_min, index_max + 1):
                distance = ranges[i]
                if 0 < distance < 0.60:
                    masked_ranges[i] = distance
                    obstacle_detected = True
                    if distance < closest_distance:
                        closest_distance = distance
                        closest_angle = angle_min + i * angle_increment

            # Publish masked scan
            masked_scan = LaserScan()
            masked_scan.header = msg.header
            masked_scan.angle_min = msg.angle_min
            masked_scan.angle_max = msg.angle_max
            masked_scan.angle_increment = msg.angle_increment
            masked_scan.time_increment = msg.time_increment
            masked_scan.scan_time = msg.scan_time
            masked_scan.range_min = msg.range_min
            masked_scan.range_max = msg.range_max
            masked_scan.ranges = masked_ranges
            self.masked_scan_publisher.publish(masked_scan)

            # Publish obstacle status
            obstacle_status = Bool()
            obstacle_status.data = obstacle_detected
            self.obstacle_detector_publisher.publish(obstacle_status)

            if obstacle_detected:
                angle_deg = math.degrees(closest_angle)
                self.logger.warn(
                    f"Obstacle Detected: True at {angle_deg:.2f}° and {closest_distance:.2f}m."
                )
            else:
                self.logger.info("Obstacle Detected: False")

        except Exception as e:
            self.logger.error(f"Error in LaserScan callback: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
