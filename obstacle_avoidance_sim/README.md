# Obstacle-Avoiding Robot — Gazebo Fortress + ROS 2 Humble

A differential-drive robot wanders a walled arena, uses a 2D LiDAR to detect
obstacles, and steers toward open space to avoid them.

**Stack:** Ubuntu 22.04 · ROS 2 Humble · Gazebo Fortress (Ignition) · `ros_gz` bridge

```
obstacle_avoidance_sim/
├── obstacle_world.sdf    # the world: arena, obstacles, robot, LiDAR, diff-drive
├── obstacle_avoider.py   # ROS 2 node: reads /scan, publishes /cmd_vel
├── avoid.launch.py       # starts Gazebo + bridge + node together
└── README.md
```

## 0. Check what you already have
```bash
printenv ROS_DISTRO          # should print: humble
ign gazebo --version         # should print Fortress (6.x)
ros2 pkg list | grep ros_gz  # should list ros_gz_bridge, ros_gz_sim
```
If all three work, skip to step 2.

## 1. Install (only if a check above failed)
```bash
sudo apt update
sudo apt install ros-humble-ros-gz
# If `ign gazebo` is still not found, install Gazebo Fortress itself:
sudo apt install ignition-fortress
```

## 2. Run it
```bash
source /opt/ros/humble/setup.bash
ros2 launch ~/obstacle_avoidance_sim/avoid.launch.py
```
Gazebo opens, the robot starts driving forward, and turns away whenever it
gets within 0.8 m of a wall or obstacle.

### Sanity checks (new terminal, each `source /opt/ros/humble/setup.bash` first)
```bash
ros2 topic list                 # expect /scan, /cmd_vel, /odom
ros2 topic echo /scan --once    # confirm LiDAR data is flowing into ROS
ros2 topic hz /cmd_vel          # confirm the node is commanding the robot
```

## 3. (Optional) Drive it yourself instead
Kill the launch, then:
```bash
ign gazebo -r ~/obstacle_avoidance_sim/obstacle_world.sdf      # terminal 1
ros2 run ros_gz_bridge parameter_bridge \
  /cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist         # terminal 2
sudo apt install ros-humble-teleop-twist-keyboard
ros2 run teleop_twist_keyboard teleop_twist_keyboard           # terminal 3
```

---

## Troubleshooting

**`ign: command not found`** — Gazebo Fortress isn't installed (see step 1).

**Robot doesn't move / no `/scan`** — In a new terminal: `ign topic -l`.
You should see `/scan`, `/cmd_vel`, `/odom`. If the LiDAR topic has a different
name, edit the `/scan` line in `avoid.launch.py` to match.

**You have Gazebo Garden or Harmonic, not Fortress** (`gz sim --version` works
but `ign gazebo` doesn't). Make three swaps:
- launch file: `['ign', 'gazebo', ...]` → `['gz', 'sim', ...]`
- launch file bridge: `ignition.msgs.*` → `gz.msgs.*`
- world file plugins: `ignition-gazebo-*-system` → `gz-sim-*-system`,
  and `ignition::gazebo::systems::*` → `gz::sim::systems::*`

**Compiler/launch can't find the files** — make sure all four files are in the
same folder and you launched the file by its full path.

**Robot tips over or jitters** — lower `<max_linear_velocity>` /
`<max_angular_velocity>` in the DiffDrive plugin, or `FORWARD_SPEED` in the node.

---

## How to tune the behaviour (in `obstacle_avoider.py`)
- `SAFE_DISTANCE` — how early it reacts (bigger = more cautious).
- `FORWARD_SPEED` / `TURN_SPEED` — cruise and turn speeds.
- `FRONT_ARC_DEG` — how wide a cone counts as "ahead".
