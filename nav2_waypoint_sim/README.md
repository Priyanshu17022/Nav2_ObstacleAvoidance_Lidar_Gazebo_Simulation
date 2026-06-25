# Nav2 Waypoint Navigation — Gazebo Fortress + ROS 2 Humble

A custom differential-drive robot navigates a walled arena to a sequence of
waypoints. It builds a map **live** with `slam_toolbox`, plans collision-free
paths with **Nav2**, and follows them while avoiding obstacles using its LiDAR.

**Stack:** Ubuntu 22.04 · ROS 2 Humble · Gazebo Fortress · `ros_gz` · Nav2 · slam_toolbox

```
nav2_waypoint_sim/
├── obstacle_world.sdf     # arena + robot + LiDAR + diff-drive (Gazebo)
├── nav2_params.yaml       # Nav2 config, tuned for THIS robot
├── bringup.launch.py      # starts Gazebo + bridges + TF + SLAM + Nav2 + RViz
├── waypoint_follower.py   # sends the robot through the waypoint list
└── README.md
```

## The transform tree (the thing that usually breaks — already wired here)
```
map  ──(slam_toolbox)──►  odom  ──(Gazebo DiffDrive)──►  base_link  ──(static tf)──►  lidar_link
```
Every node uses **sim time** (`/clock` is bridged from Gazebo), and the laser's
frame is force-set to `lidar_link` so Nav2/SLAM can transform the scan.

---

## 0. Check your environment
```bash
printenv ROS_DISTRO            # humble
ign gazebo --version           # Fortress 6.x
ros2 pkg list | grep -E "nav2_bringup|slam_toolbox|ros_gz"
```

## 1. Install anything missing
```bash
sudo apt update
sudo apt install ros-humble-ros-gz \
                 ros-humble-navigation2 \
                 ros-humble-nav2-bringup \
                 ros-humble-slam-toolbox
# If `ign gazebo` is still not found:
sudo apt install ignition-fortress
```

## 2. Run it — two terminals

**Terminal 1 — bring up the whole stack:**
```bash
source /opt/ros/humble/setup.bash
ros2 launch ~/nav2_waypoint_sim/bringup.launch.py
```
Wait ~15–20 s. Gazebo and RViz open; in RViz you should see the robot, a map
starting to build, and the costmaps (coloured inflation around obstacles).

**Terminal 2 — send the waypoints:**
```bash
source /opt/ros/humble/setup.bash
python3 ~/nav2_waypoint_sim/waypoint_follower.py
```
The robot plans a path and drives to each waypoint in turn, pausing 1 s at each.

### Alternative: click goals in RViz instead of the script
In RViz, use the **"Nav2 Goal"** button to send a single goal, or the
**Waypoint mode** in the Nav2 panel to click several points then press
**"Start Waypoint Following"**.

---

## Verify the plumbing (new terminal, source first)
```bash
ros2 topic echo /clock --once     # sim time is bridged
ros2 topic echo /scan --once      # laser data reaching ROS
ros2 run tf2_tools view_frames    # check map->odom->base_link->lidar_link
ros2 topic echo /map --once       # slam_toolbox is publishing a map
```

---

## Troubleshooting

**Nav2 nodes don't activate / "waiting for transform"** — almost always a TF or
sim-time problem. Run `ros2 run tf2_tools view_frames` and confirm the full
chain `map -> odom -> base_link -> lidar_link` exists with no gaps.

**`waypoint_follower.py` hangs at "Waiting for Nav2 + SLAM"** — slam_toolbox may
not be reporting active under that name. Open the script and replace
`nav.waitUntilNav2Active(localizer='slam_toolbox')` with `time.sleep(15)`.

**Robot plans a path but won't move / oscillates** — lower `max_vel_x` and
`max_vel_theta` in `nav2_params.yaml` (controller_server → FollowPath), or raise
`xy_goal_tolerance`.

**Costmap shows no obstacles** — the laser frame isn't resolving. Confirm the
scan bridge's `override_frame_id` is `lidar_link` and the static TF is running.

**You have Gazebo Garden / Harmonic, not Fortress** (`gz sim` works, `ign gazebo`
doesn't). In `bringup.launch.py`: `['ign','gazebo',...]` → `['gz','sim',...]`
and every `ignition.msgs.*` → `gz.msgs.*`. In `obstacle_world.sdf`:
`ignition-gazebo-*-system` → `gz-sim-*-system` and
`ignition::gazebo::systems::*` → `gz::sim::systems::*`.

**Want to change the route** — edit the `WAYPOINTS` list in
`waypoint_follower.py`. Coordinates are in metres, relative to the arena centre
(where the robot starts). The arena is ~8×8 m, so keep waypoints within ±3.3.
