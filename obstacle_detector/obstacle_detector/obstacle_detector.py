import math
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
from ackermann_msgs.msg import AckermannDrive
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
from builtin_interfaces.msg import Duration  # ✅ Added for lifetime

class ObstacleDetector(Node):
    def __init__(self, log_capture=None):
        super().__init__('obstacle_detector')

        # Use RELIABLE QoS to match most LIDAR publishers
        scan_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,  # ✅ Keep this as you had
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        # Publisher QoS for obstacle detection
        detect_qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )

        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, scan_qos)

        self.create_subscription(
            AckermannDrive, '/ackermann_drive', self.ackermann_callback, 10)

        self.obstacle_detector_publisher = self.create_publisher(
            Bool, '/obstacle_detected', detect_qos)

        self.marker_pub = self.create_publisher(
            MarkerArray, '/obstacle_window_markers', 10)

        self.logger = log_capture or self.get_logger()
        self.logger.info("Obstacle Detector Node started.")

        self.current_steering_deg = 0.0
        self.base_left_deg = -100.0
        self.base_right_deg = -30.0
        self.max_extension = 30.0

        self.last_window = None
        self.last_obstacle = None
        self.last_detection = False

    def ackermann_callback(self, msg: AckermannDrive):
        self.current_steering_deg = math.degrees(msg.steering_angle)

    def scan_callback(self, msg: LaserScan):
        self.logger.info("Scan received!")  # Debug log

        ranges = msg.ranges
        angle_min = math.degrees(msg.angle_min)
        angle_increment = math.degrees(msg.angle_increment)

        steering_clamped = max(-30.0, min(30.0, self.current_steering_deg))
        left_extend = self.max_extension * max(0.0, steering_clamped / 30.0)
        right_extend = self.max_extension * max(0.0, -steering_clamped / 30.0)

        window_left_deg = self.base_left_deg - left_extend
        window_right_deg = self.base_right_deg + right_extend

        index_min = max(0, int((window_left_deg - angle_min) / angle_increment))
        index_max = min(len(ranges) - 1, int((window_right_deg - angle_min) / angle_increment))

        obstacle_detected = False
        closest_distance = float('inf')
        closest_angle = None

        for i in range(index_min, index_max + 1):
            if i >= len(ranges): break
            distance = ranges[i]
            if distance and math.isfinite(distance) and 0.05 < distance < 0.6:
                obstacle_detected = True
                if distance < closest_distance:
                    closest_distance = distance
                    closest_angle = math.radians(angle_min + i * angle_increment)

        self.last_window = (window_left_deg, window_right_deg)
        self.last_obstacle = (
            (math.degrees(closest_angle), closest_distance)
            if obstacle_detected else None
        )
        self.last_detection = obstacle_detected

        msg_out = Bool()
        msg_out.data = obstacle_detected
        self.obstacle_detector_publisher.publish(msg_out)

        if obstacle_detected:
            self.logger.warn(f"Obstacle at {math.degrees(closest_angle):.1f}°, {closest_distance:.2f} m")
        else:
            self.logger.info("No obstacle")

        self.publish_visualization(
            msg, window_left_deg, window_right_deg, steering_clamped,
            closest_angle, closest_distance if obstacle_detected else None
        )

    def publish_visualization(self, msg, window_left_deg, window_right_deg, steering_deg,
                              closest_angle, closest_distance):
        marker_array = MarkerArray()
        frame_id = msg.header.frame_id

        # ✅ Correct lifetime creation
        lifetime = Duration()
        lifetime.sec = 0
        lifetime.nanosec = int(0.2 * 1e9)

        # Window edges
        for i, angle_deg in enumerate([window_left_deg, window_right_deg]):
            angle_rad = math.radians(angle_deg)
            p = Point(x=math.cos(angle_rad)*2.0, y=math.sin(angle_rad)*2.0)

            marker = Marker()
            marker.header.frame_id = frame_id
            marker.header.stamp = msg.header.stamp
            marker.ns = "window"
            marker.id = i
            marker.type = Marker.ARROW
            marker.action = Marker.ADD
            marker.lifetime = lifetime
            marker.scale.x = 0.05
            marker.scale.y = 0.1
            marker.scale.z = 0.1
            marker.color.r = 0.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            marker.color.a = 1.0
            marker.pose.orientation.w = 1.0
            marker.points = [Point(), p]
            marker_array.markers.append(marker)

        # Steering direction
        angle_rad = math.radians(steering_deg)
        p = Point(x=math.cos(angle_rad)*2.0, y=math.sin(angle_rad)*2.0)

        marker = Marker()
        marker.header.frame_id = frame_id
        marker.header.stamp = msg.header.stamp
        marker.ns = "steering"
        marker.id = 10
        marker.type = Marker.ARROW
        marker.action = Marker.ADD
        marker.lifetime = lifetime
        marker.scale.x = 0.03
        marker.scale.y = 0.06
        marker.scale.z = 0.06
        marker.color.r = 1.0
        marker.color.g = 1.0
        marker.color.b = 0.0
        marker.color.a = 1.0
        marker.pose.orientation.w = 1.0
        marker.points = [Point(), p]
        marker_array.markers.append(marker)

        # Obstacle point
        if closest_angle is not None:
            obs_x = math.cos(closest_angle) * closest_distance
            obs_y = math.sin(closest_angle) * closest_distance

            marker = Marker()
            marker.header.frame_id = frame_id
            marker.header.stamp = msg.header.stamp
            marker.ns = "obstacle"
            marker.id = 20
            marker.type = Marker.SPHERE
            marker.action = Marker.ADD
            marker.lifetime = lifetime
            marker.scale.x = 0.2
            marker.scale.y = 0.2
            marker.scale.z = 0.2
            marker.color.r = 1.0
            marker.color.g = 0.0
            marker.color.b = 0.0
            marker.color.a = 1.0
            marker.pose.position.x = obs_x
            marker.pose.position.y = obs_y
            marker.pose.orientation.w = 1.0
            marker_array.markers.append(marker)

        self.marker_pub.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()