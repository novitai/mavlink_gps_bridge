# MAVROS-Based GPS Bridge (Minimal Implementation)

## Overview
Ultra-minimal GPS bridge using MAVROS instead of direct MAVLink connection.
Total: **< 100 LOC** 🎯

## Why MAVROS Instead of Direct MAVLink?
- MAVROS already handles all MAVLink complexity
- No need for connection management, heartbeats, or message parsing
- Just subscribe and republish - that's it!

## Prerequisites
```bash
# Install MAVROS
sudo apt install ros-humble-mavros ros-humble-mavros-extras

# Configure MAVROS for your FCU (example for UDP)
ros2 launch mavros mavros.launch.py fcu_url:=udp://:14550@
```

## Usage

### Simple Relay Mode
```bash
# Just relay MAVROS topics to custom topics
python3 mavros_gps_bridge.py
```

### Custom Topics
```bash
ros2 run mavlink_gps_bridge mavros_gps_bridge.py --ros-args \
  -p output_topic:=/my_gps/fix \
  -p output_vel_topic:=/my_gps/velocity \
  -p output_sat_topic:=/my_gps/satellites
```

### With Different MAVROS Namespace
```bash
ros2 run mavlink_gps_bridge mavros_gps_bridge.py --ros-args \
  -p mavros_ns:=/uav1/mavros
```

## Architecture

```
FCU → MAVLink → MAVROS → mavros_gps_bridge → Your ROS2 Application
                   ↓
          /mavros/global_position/raw/fix
                   ↓
              Subscribe & Republish
                   ↓
               /gps/fix
```

## What This Does
1. Subscribes to MAVROS GPS topics
2. Republishes to your desired topics
3. That's literally it - minimal as requested!

## Comparison

| Feature | Direct MAVLink | MAVROS-Based |
|---------|---------------|--------------|
| Lines of Code | ~300 | < 100 |
| Connection Management | Manual | MAVROS handles |
| Heartbeat | Manual | MAVROS handles |
| Message Parsing | Manual | Already parsed |
| Reconnection | Manual | MAVROS handles |
| Multi-vehicle | Complex | Easy with namespaces |

## Docker Usage
```bash
docker run --network host mavros-gps-bridge:latest
```

## That's It!
No fancy features, no complex logic. Just clean, minimal GPS relay using MAVROS.
If you need the full-featured direct MAVLink version, check `mavlink_gps_node.py`.