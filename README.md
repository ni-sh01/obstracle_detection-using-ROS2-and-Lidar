# Obstacle_detection
ROS2 Obstacle_detection repository(Team Elite).

## Main Contributor
Nirsitha ([@nir2097s](https://git.hs-coburg.de/nir2097s))

## Component Description

The ObstacleDetection component monitors real-time LiDAR scan data (/scan) to determine the presence of obstacles in the vehicle’s surroundings. It performs a simple proximity check and publishes a boolean flag (/obstacle_detected) indicating whether any obstacle is within a predefined range.

---

<div align="center">
    <img src="obstacle_detector/interface.PNG" height=500, width=800>
</div>

---

## Table of Contents
- [Nodes](#nodes)
- [RQT_graph](#rqt_graph)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [License](#license)


## Nodes
### Node: `ObstacleDetection`
#### Topics

### 🧾 Obstacle_detection – Topic Interface Table

| **Topic**                   | **Input/Output** | **Message Type**               | *Description**                                                  |
|----------------------------|---------|---------------------------------|------------------------------------------------------------------|
| `/sacn`                | Input   | `sensor_msgs/msg/LaserScan`     | Subscribes /scan for Raw LiDAR data that is used to detect obstacles in various regions.                 |
| `obstacle_detected`         | Output  | `std_msgs/msg/Bool` | Publishes obstacle data (/obstacle_detected)to Master controler.      |

## RQT_graph
---
<div align="center">
    <img src="rosgraph.png" height=500, width=800>
</div>
---

## User Story
C2.1 As an Obstacle Detection Component, I want to continuously detect and classify obstacles on the road using LiDAR So that the shuttle can avoid collisions and navigate safely.

## Acceptance Criteria:
AC1: The obstacle detection component subscribes /scan topic from LIDAR sensor
AC2: The obstacle detection component must filter and declare the objects within the Defined angular range -100 and 30 and radius 0.6m as obstacles
AC3: The obstacle detection component publish the obstacle_detected=true if obstacle is detected
AC4: The obstacle detection component publish the obstacle_detected=false, If no obstacle detected.
   
## Functionality

The ObstacleDetection is a ROS 2 node designed to detect nearby obstacles using LaserScan data. It identifies obstacles in a specific angular and distance range and publishes detection status to inform other system components (e.g., Master controler or TrajectoryPlanner).


---


## Features

- **Subscribes to** `/scan` (`sensor_msgs/msg/LaserScan`)  
- **Publishes to** `/obstacle_detected` (`std_msgs/msg/Bool`)  
- Detects obstacles within:
  - **Angular range:** -100° to -30°
  - **Distance:** less than 0.6 meters  
- Logs detection results in real-time:
  - If obstacle detected: logs closest distance and angle
  - Otherwise: logs `Obstacle Detected: False`  
- Handles exceptions gracefully without crashing (e.g., `IndexError` or processing errors)

---

| Parameter           | Value               |
|---------------------|---------------------|
| Angle Range         | -100° to -30°       |
| Distance Threshold  | 0.6 meters          |
| QoS Profile         | Best Effort, Keep Last (depth 5) |


## Logging

- Logs closest obstacle distance and angle when detected.
- Logs `Obstacle Detected: False` if no obstacle is within range.
- Logs exceptions without stopping the node.



## Installation
1. Clone the repository:
```bash
 git clone https://git.hs-coburg.de/Team_ELITE/Obstacle_detection.git
```
2. Build the package:
```bash
 colcon build --packages-select ObstacleDetection
```
3. Source the workspace:
```bash
 source install/setup.bash
```
4. start new terminal connect to the jetson, run the lidar node
```bash
 ros2 run ydlidar ydlidar_node
```


## Usage
### Launching the Nodes
To launch all of the nodes in package, run the following command:

```bash
ros2 run Obstacle_detection Obstacle_detector
```

## Testing
### Unit Tests
To run the unit tests for this package, use the following command:

```bash
colcon test --packages-select tj_planner
```

## License

This project is licensed under the **Apache 2.0 License** - see the [LICENSE](LICENSE) file for details.