# 🚀 MAVLink GPS Bridge - 5 Minute Setup Guide

## What This Does
Your flight controller has GPS → This tool reads it → Publishes to ROS2 → You see it in Foxglove

## Prerequisites Check
```bash
# Check if you have Python
python3 --version
# Should show 3.8 or higher

# Check if you have ROS2
ros2 --version
# If not, this guide includes Docker (no ROS2 needed!)
```

## Option 1: Direct Python (If You Have ROS2)

### Step 1: Clone and Install
```bash
# Get the code
git clone https://github.com/novitai/mavlink_gps_bridge.git
cd mavlink_gps_bridge

# Install MAVLink library
pip3 install pymavlink
```

### Step 2: Find Your Connection

**For Network (UDP) - Most Common:**
```bash
# Your flight controller broadcasts to port 14550 usually
python3 mavlink_gps_bridge/mavlink_gps_node.py udp:0.0.0.0:14550
```

**For Serial (USB):**
```bash
# First, find your device
ls /dev/ttyUSB* /dev/ttyACM*
# You'll see something like /dev/ttyUSB0 or /dev/ttyACM0

# Connect (change ttyUSB0 to your device)
python3 mavlink_gps_bridge/mavlink_gps_node.py serial:/dev/ttyUSB0:57600
```

### Step 3: Verify It's Working
```bash
# In another terminal
ros2 topic echo /gps/fix
```

You should see GPS coordinates flowing!

## Option 2: Docker (No ROS2 Installation Needed!)

### Step 1: Get Docker
```bash
# Install Docker if you don't have it
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

### Step 2: Run the Bridge
```bash
# For network connection (UDP)
docker run --rm --network host ghcr.io/novitai/mavlink-gps-bridge:latest \
  ros2 run mavlink_gps_bridge mavlink_gps_node udp:0.0.0.0:14550

# For serial connection
docker run --rm --network host --device=/dev/ttyUSB0 \
  ghcr.io/novitai/mavlink-gps-bridge:latest \
  ros2 run mavlink_gps_bridge mavlink_gps_node serial:/dev/ttyUSB0:57600
```

## Foxglove Visualization

### Step 1: Install Foxglove Bridge
```bash
# On your ROS2 system
sudo apt install ros-humble-foxglove-bridge
ros2 run foxglove_bridge foxglove_bridge
```

### Step 2: Connect Foxglove Studio
1. Download Foxglove Studio: https://foxglove.dev/download
2. Open Foxglove Studio
3. Click "Open connection"
4. Choose "Foxglove WebSocket"
5. Enter: `ws://YOUR_JETSON_IP:8765`
6. Add a Map panel
7. Select topic: `/gps/fix`
8. You'll see your GPS position on the map!

## Common Issues & Solutions

### "No GPS Data"
```bash
# Check if flight controller is sending data
python3 test_mavlink_connection.py udp:0.0.0.0:14550
# Should show "Heartbeat received" and GPS messages
```

### "Permission Denied on Serial"
```bash
# Add yourself to dialout group
sudo usermod -aG dialout $USER
# Logout and login again
```

### "Port 14550 Already in Use"
```bash
# QGC might be using it, try different port
python3 mavlink_gps_bridge/mavlink_gps_node.py udp:0.0.0.0:14551
```

### "Can't Find Device"
```bash
# List all serial devices
ls /dev/tty*
# Orange Cube usually shows as /dev/ttyACM0
```

## Full Setup Example (Jetson + Pixhawk)

```bash
# 1. Connect Pixhawk to Jetson via USB
# 2. Find the device
ls /dev/ttyACM*
# Output: /dev/ttyACM0

# 3. Run the bridge
cd mavlink_gps_bridge
python3 mavlink_gps_bridge/mavlink_gps_node.py serial:/dev/ttyACM0:115200

# 4. In another terminal, verify
ros2 topic hz /gps/fix
# Should show ~5-10 Hz

# 5. Check the actual GPS data
ros2 topic echo /gps/fix --once
```

## Network Setup (Multiple Devices)

If your flight controller broadcasts MAVLink over network:

```bash
# On Jetson (where FC is connected)
python3 mavlink_gps_bridge/mavlink_gps_node.py udp:0.0.0.0:14550

# On your laptop (same network)
ros2 topic echo /gps/fix  # See the data!
```

## Testing Without Real GPS

We include a fake GPS generator for testing:

```bash
# Terminal 1: Start fake GPS
python3 fake_gps_generator.py udpout:127.0.0.1:14550

# Terminal 2: Run bridge
python3 mavlink_gps_bridge/mavlink_gps_node.py udp:0.0.0.0:14550

# Terminal 3: See fake GPS data
ros2 topic echo /gps/fix
```

## Auto-Start on Boot

Create a systemd service:

```bash
sudo nano /etc/systemd/system/mavlink-gps-bridge.service
```

Paste this:
```ini
[Unit]
Description=MAVLink GPS Bridge
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/mavlink_gps_bridge
ExecStart=/usr/bin/python3 /home/YOUR_USERNAME/mavlink_gps_bridge/mavlink_gps_bridge/mavlink_gps_node.py udp:0.0.0.0:14550
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable it:
```bash
sudo systemctl enable mavlink-gps-bridge
sudo systemctl start mavlink-gps-bridge
```

## That's It! 🎉

You should now have GPS data flowing from your flight controller to ROS2!

**Still stuck?** The test script will diagnose issues:
```bash
python3 test_mavlink_connection.py udp:0.0.0.0:14550
```

This will tell you exactly what's working and what's not.