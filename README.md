# MAVLink GPS Bridge for ROS2

[![CI](https://github.com/Gozgur/mavlink_gps_bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/Gozgur/mavlink_gps_bridge/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/Gozgur/mavlink_gps_bridge/branch/main/graph/badge.svg)](https://codecov.io/gh/Gozgur/mavlink_gps_bridge)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11-blue)](https://www.python.org/)
[![ROS2](https://img.shields.io/badge/ROS2-Humble%20%7C%20Iron-green)](https://docs.ros.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A ROS2 node that reads GPS data from MAVLink messages and publishes it as ROS2 NavSatFix messages. This allows integration of MAVLink-based flight controllers with ROS2 systems.

## 🚀 Quick Start (One-Click Deployment)

```bash
# Clone and deploy automatically
git clone https://github.com/novitai/mavlink_gps_bridge.git
cd mavlink_gps_bridge
sudo ./deploy.sh
```

**⚠️ CRITICAL**: After deployment, configure your Orange Cube in Mission Planner:
- Set `SR1_POSITION = 10` (or SR3_POSITION for ttyTHS1)
- Set `SR1_RAW_SENS = 10`
- Write parameters and reboot

### Deployment Script Features

The deployment script (`deploy.sh`) will:
- 🔍 **Auto-detect Orange Cube** on any serial port (USB0, USB1, USB2, ACM0, THS1, etc.)
- 🎯 **Test each port** for MAVLink heartbeat to find the correct device
- 🔧 **Try multiple baud rates** (115200, 57600, 921600)
- 🐳 **Install Docker** if not present
- 📦 **Build and deploy** the ROS2 container
- 🔄 **Auto-restart** on system reboot
- 📊 **Enable Foxglove** visualization on port 8765

### Advanced Usage

```bash
# Manual port selection (if auto-detect fails)
SERIAL_PORT=/dev/ttyUSB2 sudo ./deploy.sh

# Specify both port and baud rate
SERIAL_PORT=/dev/ttyACM0 BAUD_RATE=57600 sudo ./deploy.sh

# Diagnostic mode - check system status
sudo ./deploy.sh --diagnose

# Fix mode - restart with current settings
sudo ./deploy.sh --fix

# Uninstall completely
sudo ./deploy.sh --uninstall
```

For manual installation, see below. For issues, check [Troubleshooting Guide](docs/TROUBLESHOOTING.md).

## Features

- Reads GPS data from MAVLink protocol (UDP, Serial, or TCP)
- Publishes standard ROS2 `sensor_msgs/NavSatFix` messages
- Supports various GPS fix types (No Fix, 2D, 3D, DGPS, RTK)
- Configurable connection parameters
- Automatic reconnection on connection loss
- Foxglove compatible for visualization

## Installation

### Prerequisites

1. Install ROS2 (Humble, Iron, or newer)
2. Install pymavlink:
```bash
pip3 install pymavlink
```

### Build the Package

```bash
# Navigate to your ROS2 workspace
cd ~/ros2_ws/src

# Copy the mavlink_gps_bridge folder here
cp -r /path/to/mavlink_gps_bridge .

# Build the package
cd ~/ros2_ws
colcon build --packages-select mavlink_gps_bridge

# Source the workspace
source install/setup.bash
```

## Usage

### Basic Usage (UDP)

Default configuration listens for MAVLink messages on UDP port 14550:

```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py
```

### Serial Connection

For serial connection to flight controller:

```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py connection_string:="serial:/dev/ttyUSB0:57600"
```

### Custom UDP Port

```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py connection_string:="udp:0.0.0.0:14551"
```

### TCP Connection

```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py connection_string:="tcp:192.168.1.100:5760"
```

### With Custom Parameters

```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py \
    connection_string:="udp:0.0.0.0:14550" \
    publish_rate:=5.0 \
    frame_id:="gps_frame"
```

### Using Parameter File

```bash
ros2 run mavlink_gps_bridge mavlink_gps_node --ros-args --params-file config/mavlink_gps_params.yaml
```

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `connection_string` | string | `udp:0.0.0.0:14550` | MAVLink connection string |
| `connection_timeout` | double | `10.0` | Connection timeout in seconds |
| `publish_rate` | double | `10.0` | GPS publish rate in Hz |
| `frame_id` | string | `gps` | Frame ID for GPS messages |

## Topics

### Published Topics

- `/gps/fix` (`sensor_msgs/NavSatFix`) - GPS position data

## Visualization with Foxglove

1. Install Foxglove Studio: https://foxglove.dev/download

2. Start the MAVLink GPS bridge:
```bash
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py
```

3. Open Foxglove and connect to your ROS2 system:
   - For local: ws://localhost:8765
   - For remote: ws://YOUR_IP:8765

4. Add a Map panel and configure it to use `/gps/fix` topic

5. You should see the GPS position on the map

## Hardware Setup

```
[GPS] → [Flight Controller] → [MAVLink] → [Jetson/Pi] → [ROS2]
                           ↓
                      [QGroundControl]
```

1. GPS connected to flight controller (e.g., Pixhawk)
2. Flight controller outputs MAVLink messages via:
   - Ethernet (UDP broadcast)
   - Serial (UART/USB)
   - WiFi telemetry module
3. Jetson/Pi runs this ROS2 node to convert MAVLink GPS to NavSatFix

## Troubleshooting

### No GPS Data

1. Check MAVLink connection:
```bash
# Test MAVLink connection with mavproxy
mavproxy.py --master=udp:0.0.0.0:14550
```

2. Verify GPS fix on flight controller (check QGroundControl)

3. Check correct connection string:
   - UDP: Ensure correct port and network
   - Serial: Check device permissions (`sudo chmod 666 /dev/ttyUSB0`)

### Wrong GPS Position

- Ensure GPS has clear sky view
- Wait for GPS to acquire satellites (can take 1-2 minutes)
- Check GPS module configuration in flight controller

### Connection Issues

- For UDP: Check firewall settings
- For Serial: Ensure correct baud rate
- Try increasing `connection_timeout` parameter

## Testing

Monitor GPS output:
```bash
ros2 topic echo /gps/fix
```

Check publishing rate:
```bash
ros2 topic hz /gps/fix
```

## License

MIT