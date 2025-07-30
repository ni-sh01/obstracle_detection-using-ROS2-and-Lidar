import math
import rclpy

from ackermann_msgs.msg import AckermannDrive
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool

from obstacle_detector.obstacle_detector import ObstacleDetector

def angle_to_index(angle_deg, angle_min_deg, angle_increment_deg):
    return int(round((angle_deg - angle_min_deg) / angle_increment_deg))

def test_obstacle_detector():
    """Test the obstacle detector behavior with various scan and steering inputs."""
    rclpy.init()
    node = ObstacleDetector()

    detected_result = {'data': None}

    def detected_cb(msg):
        detected_result['data'] = msg.data

    scan_pub = node.create_publisher(LaserScan, '/scan', 10)
    steer_pub = node.create_publisher(AckermannDrive, '/ackermann_drive', 10)
    node.create_subscription(Bool, '/obstacle_detected', detected_cb, 10)

    def publish_and_wait(scan_msg, steering_angle=0.0, timeout_sec=2.0):
        steer_msg = AckermannDrive()
        steer_msg.steering_angle = math.radians(steering_angle)
        steer_pub.publish(steer_msg)
        rclpy.spin_once(node, timeout_sec=0.1)
        scan_pub.publish(scan_msg)
        t0 = rclpy.clock.Clock().now().nanoseconds / 1e9
        while detected_result['data'] is None and (rclpy.clock.Clock().now().nanoseconds / 1e9 - t0) < timeout_sec:
            rclpy.spin_once(node, timeout_sec=0.1)
        result = detected_result['data']
        detected_result['data'] = None
        return result

    def create_scan(ranges, angle_min=-math.pi/2, angle_inc=math.radians(0.5)):
        scan = LaserScan()
        scan.angle_min = angle_min
        scan.angle_increment = angle_inc
        scan.range_min = 0.05
        scan.range_max = 10.0
        scan.ranges = ranges
        return scan

    angle_min_deg = -90.0
    angle_inc_deg = 0.5

    # ---- Test 1: No obstacle ----
    ranges = [1.0] * 360
    result = publish_and_wait(create_scan(ranges))
    assert result is False, 'Expected no obstacle'

    # ---- Test 2: Obstacle at 0.5 m (within window, -45 deg) ----
    ranges = [1.0] * 360
    idx = angle_to_index(-45.0, angle_min_deg, angle_inc_deg)
    ranges[idx] = 0.5
    result = publish_and_wait(create_scan(ranges))
    assert result is True, 'Expected obstacle'

    # ---- Test 3: Obstacle far (2m) ----
    ranges = [2.0] * 360
    result = publish_and_wait(create_scan(ranges))
    assert result is False, 'Expected no obstacle (too far)'

    # ---- Test 4: Multiple obstacles, closest at 0.3 m ----
    ranges = [1.0] * 360
    idx1 = angle_to_index(-60.0, angle_min_deg, angle_inc_deg)
    idx2 = angle_to_index(-75.0, angle_min_deg, angle_inc_deg)
    ranges[idx1] = 0.8
    ranges[idx2] = 0.3
    result = publish_and_wait(create_scan(ranges))
    assert result is True, 'Expected obstacle (closest 0.3m)'

    # ---- Test 5: Steering +30°, obstacle in shifted window (e.g., -40 deg) ----
    ranges = [1.0] * 360
    idx = angle_to_index(-40.0, angle_min_deg, angle_inc_deg)
    ranges[idx] = 0.4
    result = publish_and_wait(create_scan(ranges), steering_angle=30.0)
    assert result is True, 'Expected obstacle with right steering'

    # ---- Test 6: Steering -30°, obstacle in shifted window (place at -90 deg) ----
    ranges = [1.0] * 360
    idx = angle_to_index(-90.0, angle_min_deg, angle_inc_deg)
    ranges[idx] = 0.4
    result = publish_and_wait(create_scan(ranges), steering_angle=-30.0)
    assert result is True, 'Expected obstacle with left steering'

    node.destroy_node()
    rclpy.shutdown()
