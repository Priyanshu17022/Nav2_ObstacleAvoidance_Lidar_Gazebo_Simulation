# Autonomous Navigation using ROS 2 Nav2, SLAM Toolbox and Gazebo Fortress

## Overview

This project demonstrates a complete autonomous navigation pipeline for a differential drive mobile robot using **ROS 2 Humble**, **Gazebo Fortress**, **SLAM Toolbox**, and the **ROS 2 Navigation Stack (Nav2)**. The robot is capable of generating a map of an unknown environment, localizing itself, avoiding obstacles, and autonomously navigating through multiple predefined waypoints.

The project serves as a complete simulation environment for understanding and implementing modern autonomous mobile robot navigation before deploying algorithms on real hardware.

---

## Features

* Differential drive mobile robot simulation
* Gazebo Fortress simulation environment
* 2D LiDAR integration
* Real-time SLAM using SLAM Toolbox
* ROS-Gazebo communication using `ros_gz_bridge`
* Complete TF tree configuration
* Autonomous waypoint navigation
* Global and local path planning
* Dynamic obstacle avoidance
* RViz visualization
* Fully configurable Nav2 parameters

---

## Technologies Used

* ROS 2 Humble
* Gazebo Fortress
* Nav2 (Navigation Stack)
* SLAM Toolbox
* ros_gz_bridge
* TF2
* RViz2
* Python

---

## Project Structure

```text
nav2_waypoint_sim/
│
├── bringup.launch.py          # Main launch file
├── obstacle_world.sdf         # Gazebo world
├── nav2_params.yaml           # Nav2 configuration
├── slam_params.yaml           # SLAM Toolbox configuration
├── odom_tf_publisher.py       # Publishes odom → base_link transform
├── waypoint_follower.py       # Sends autonomous navigation goals
└── README.md
```

---

## Problem Statement

The objective of this project is to develop an autonomous mobile robot capable of navigating through an unknown indoor environment without human intervention. The robot should perceive its surroundings using LiDAR, generate a map in real time, localize itself accurately, avoid obstacles, and autonomously navigate to multiple predefined waypoints. The complete system is designed and validated in simulation before deployment on a physical robot.

---

## Solution

The project implements a complete autonomous navigation framework using ROS 2 and Gazebo Fortress. A differential drive robot equipped with a 2D LiDAR sensor is simulated in Gazebo, while `ros_gz_bridge` enables communication between Gazebo and ROS 2 by bridging odometry, laser scans, velocity commands, and simulation time. A custom TF publisher maintains the required transform hierarchy, and SLAM Toolbox generates an occupancy grid map while estimating the robot's pose. The ROS 2 Navigation Stack (Nav2) performs global path planning, local trajectory generation, motion control, recovery behaviors, and obstacle avoidance. A custom waypoint follower sequentially sends navigation goals, allowing the robot to autonomously plan collision-free paths and reach each destination without manual intervention.

---

## Navigation Pipeline

```text
Gazebo Fortress
        │
        ▼
Robot Sensors
(LiDAR + Odometry)
        │
        ▼
ros_gz_bridge
        │
        ▼
TF Tree
(map → odom → base_link → lidar_link)
        │
        ▼
SLAM Toolbox
        │
        ▼
Occupancy Grid Map
        │
        ▼
Nav2 Planner
        │
        ▼
Global Path
        │
        ▼
Local Controller
        │
        ▼
Velocity Commands
        │
        ▼
Robot Motion
```

---

## Running the Simulation

Launch the complete simulation:

```bash
ros2 launch bringup.launch.py
```

In a new terminal, execute waypoint navigation:

```bash
python3 waypoint_follower.py
```

---

## Results

The developed system successfully:

* Generates a map in real time.
* Performs autonomous localization.
* Plans collision-free paths.
* Avoids static obstacles.
* Navigates through multiple waypoints autonomously.
* Visualizes the complete navigation process using RViz.

---

## Applications

* Warehouse Automation
* Indoor Delivery Robots
* Service Robots
* Autonomous Inspection Robots
* Educational Robotics
* ROS 2 Navigation Research

---

## Future Improvements

* Dynamic obstacle avoidance
* Camera-based perception
* AMCL localization with a pre-built map
* Multi-robot navigation
* Frontier-based autonomous exploration
* Real robot deployment
* Sensor fusion using IMU and wheel encoders

---

## Author

**Priyanshu Sachdeva**

Developed as part of a ROS 2 autonomous mobile robotics project demonstrating SLAM, path planning, obstacle avoidance, and waypoint navigation using the ROS 2 Navigation Stack.
