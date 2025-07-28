# 🚘 Obstacle Detection — Steering-Aware Dynamic LiDAR Detection  
*ROS 2 Component by Team ELITE*

## 👤 Main Contributor
**Nirsitha** ([@nir2097s](https://git.hs-coburg.de/nir2097s))

## Component Description

The `ObstacleDetection` component dynamically monitors LiDAR scan data and adjusts its obstacle detection window based on the **real-time steering angle** received from the trajectory planner. It detects obstacles within a context-aware field of view and informs the shuttle's decision-making system to ensure **safer and smarter navigation**.

---

<div align="center">
    <img src="obstacle_detector/component_interface.jpg" height=400, width=1000>
</div>

---

## Table of Contents
- [Nodes](#nodes)
- [RQT_graph](#rqt_graph)
- [Installation](#installation)
- [Usage](#usage)
- [Testing](#testing)
- [License](#license)


### Node: `ObstacleDetection`
#### Topics

### 🧾 Obstacle_detection – Topic Interface Table

| **Topic**                   | **I/O**   | **Message Type**                  | **Description**                                                                 |
|----------------------------|-----------|-----------------------------------|---------------------------------------------------------------------------------|
| `/scan`                    | Input     | `sensor_msgs/msg/LaserScan`       | Raw LiDAR data used for obstacle proximity analysis.                           |
| `/ackermann_drive`         | Input     | `ackermann_msgs/msg/AckermannDrive` | Provides current steering angle from trajectory planner.                       |
| `/obstacle_detected`       | Output    | `std_msgs/msg/Bool`               | Publishes obstacle presence (True/False) with RELIABLE QoS.                    |
| `/obstacle_window_markers` | Output    | `visualization_msgs/msg/MarkerArray` | Publishes the detection window, steering arrow, and detected obstacles to RViz. |

---
## RQT_graph
---
<div align="center">
    <img src="obstacle_detector/rqt.png" height=400, width=1000>
</div>

<details>
<summary><strong>📄 User Story (M5)</strong> – Click to expand</summary>

### User Story M5
**C2.1** As an Obstacle Detection Component, I want to continuously detect and classify obstacles on the road using LiDAR so that the shuttle can avoid collisions and navigate safely.

#### Acceptance M5 Criteria:
- **AC1**: The obstacle detection component subscribes to `/scan` topic from the LiDAR sensor.
- **AC2**: Filters and declares objects within the defined angular range `-100° to -30°` and radius `0.6m` as obstacles.
- **AC3**: Publishes `obstacle_detected = true` if an obstacle is detected.
- **AC4**: Publishes `obstacle_detected = false` if no obstacle is detected.

</details>


## User Story M6
**C2.1** As an Obstacle Detection Component, I want to continuously detect and classify obstacles on the road using LiDAR and consider the steering angle from the trajectory planner component, so that the shuttle can adjust its path dynamically, avoid collisions, and navigate safely.


### ✅ Acceptance Criteria M6

- **AC1**: Subscribes to `/scan` LaserScan with BEST_EFFORT QoS.
- **AC2**: Subscribes to `/ackermann_drive` AckermannDrive for real-time steering angle converted to degrees.
- **AC3**: Dynamically calculates detection window based on a base angle range -100° to -30° extended ±30° based on steering angle.
- **AC4**: Filters LiDAR data between 0.05 m and 0.6 m within the dynamic angular window.
- **AC5**: Publishes `Bool(data=True)` or `Bool(data=False)` on `/obstacle_detected` using RELIABLE QoS.
- **AC6**: Logs key events such as scan receipt, steering angle, obstacle presence, and details using ROS 2 logging.

   
## ✨ Features

- 🧭 **Steering-Aware Detection**: Dynamically adjusts angular detection window based on `/ackermann_drive` steering input.
- 🚧 **Proximity-Based Detection**: Flags obstacles within 0.05 m to 0.6 m in the dynamically adjusted angular range.
- 🧠 **Smart Signaling**: Publishes presence of obstacles to `/obstacle_detected` (Bool) with **RELIABLE QoS** for critical decision logic.
- 🖼️ **RViz Visualization**: Publishes detection cone, steering direction, and obstacle marker to `/obstacle_window_markers`.

---

## ⚙️ Functionality

- Converts incoming **steering angle** (in radians) into degrees.
- Adjusts detection **window dynamically**:
  - Base window: -100° to -30°
  - Right turn → shifts left +30
  - Left turn → shifts right -30
- Checks obstacle distance in that window: **0.05 m < distance < 0.6 m**
- Publishes:
  - `/obstacle_detected` (Bool)
  - Visualization markers for RViz
- Logs:
  - Closest obstacle info if detected
  - Window details
  - “No obstacle” status if clear

---

### 🔍 Parameter Overview

| Parameter           | Value                           |
|---------------------|----------------------------------|
| Angular Base Window | -100° to -30°                    |
| Dynamic Extension   | ±30° based on steering angle     |
| Distance Threshold  | 0.05 m – 0.6 m                   |
| Scan QoS            | Best Effort, Keep Last (Depth 10) |
| Publish QoS         | RELIABLE, Keep Last (Depth 10)   |



  ## 🔄 Logic Improvements: From Static to Smart Detection

### ❌ Old Approach
- **Fixed Window**: Hardcoded detection range from `-100° to -30°`, regardless of vehicle direction.
- **No Steering Awareness**: Missed obstacles during turns as it didn’t consider steering input.
- **Blind Zones**: Potential hazards outside the static detection cone were ignored.

### ✅ New Approach
- **Dynamic Detection Window**: Expands detection range left or right based on real-time steering angle from `/ackermann_drive`.
- **Steering-Aware Filtering**: Filters LiDAR data relative to the actual vehicle trajectory, improving detection accuracy.
- **Smarter Safety**: Minimizes blind spots and boosts hazard recognition during turns or complex paths.
---
## Output
<div align="center">
    <img src="obstacle_detector/output2.png" height=400, width=1000>
</div>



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
colcon test --packages-select Obstacle_detector
```

## License

This project is licensed under the **Apache 2.0 License** - see the [LICENSE](LICENSE) file for details.