# Troubleshooting Guide 🔧

## Quick Diagnosis
Run this first:
```bash
sudo ./deploy.sh --diagnose
```

---

## Deployment Script Issues

### Script Can't Find Orange Cube
The deployment script automatically tests all serial ports for MAVLink. If it fails:

```bash
# Method 1: Manually specify the port
SERIAL_PORT=/dev/ttyUSB2 sudo ./deploy.sh

# Method 2: Check which ports exist
ls /dev/tty* | grep -E "USB|ACM|THS"

# Method 3: Test ports manually
python3 test_gps.py --port /dev/ttyUSB0 --baud 115200
python3 test_gps.py --port /dev/ttyUSB1 --baud 115200
python3 test_gps.py --port /dev/ttyUSB2 --baud 115200
```

### Wrong Baud Rate Detected
```bash
# Override both port and baud rate
SERIAL_PORT=/dev/ttyUSB0 BAUD_RATE=57600 sudo ./deploy.sh

# Common baud rates for Orange Cube:
# 115200 (default), 57600 (older), 921600 (high-speed)
```

### Multiple Serial Devices Connected
If you have multiple USB devices and the script picks the wrong one:

```bash
# List all USB devices to identify Orange Cube
lsusb

# Find which port is Orange Cube
dmesg | grep tty

# Deploy with specific port
SERIAL_PORT=/dev/ttyUSB2 sudo ./deploy.sh
```

---

## Common Problems & Solutions

### 1. ❌ No GPS Data in ROS2

#### Symptoms
- `/gps/fix` topic exists but no messages
- `ros2 topic hz /gps/fix` shows 0 Hz

#### Solutions

**A. Check Orange Cube Parameters** ⭐ MOST COMMON
```
Mission Planner → Config/Tuning → Full Parameter List
Set: SR1_POSITION = 10
     SR1_RAW_SENS = 10
     SR1_EXTRA1 = 10
Write Params → Reboot
```

**B. Verify Here3 GPS Status**
- Red LED = No power/Error → Check CAN connection
- Yellow LED = Initializing → Wait 1 minute
- Blinking Green = No satellites → Move outside/near window
- Solid Green = GPS Fix ✓

**C. Test MAVLink Connection**
```bash
python3 test_gps.py
```

---

### 2. ❌ Container Not Starting

#### Symptoms
- `docker ps` shows no mavlink-gps-production
- Container exits immediately

#### Solutions

**A. Check Serial Port Permissions**
```bash
# Add user to dialout group
sudo usermod -aG dialout $USER
logout  # Then login again

# Fix port permissions
sudo chmod 666 /dev/ttyTHS1
```

**B. Verify Serial Port Exists**
```bash
ls -la /dev/tty* | grep -E "THS|USB|ACM"
# Should show your port
```

**C. Check Docker Logs**
```bash
docker logs mavlink-gps-production
# Look for error messages
```

---

### 3. ❌ Wrong Serial Port/Baud Rate

#### Symptoms
- No heartbeat from Orange Cube
- Connection timeout errors

#### Solutions

**A. Find Correct Port**
```bash
# List all serial ports
ls /dev/tty* | grep -E "USB|THS|ACM"

# Common ports:
# Jetson Orin: /dev/ttyTHS1
# USB adapter: /dev/ttyUSB0
# Arduino style: /dev/ttyACM0
```

**B. Test Different Baud Rates**
```bash
# Try common rates
python3 test_gps.py --port /dev/ttyTHS1 --baud 115200
python3 test_gps.py --port /dev/ttyTHS1 --baud 57600
python3 test_gps.py --port /dev/ttyTHS1 --baud 921600
```

**C. Update Configuration**
```bash
# Edit environment file
nano .env

# Set correct values:
SERIAL_PORT=/dev/ttyUSB0
BAUD_RATE=57600

# Restart container
docker restart mavlink-gps-production
```

---

### 4. ❌ Foxglove Not Connecting

#### Symptoms
- Can't access http://jetson-ip:8765
- Connection refused error

#### Solutions

**A. Check Port is Open**
```bash
# Check if port 8765 is listening
netstat -tuln | grep 8765
```

**B. Check Firewall**
```bash
# Allow port 8765
sudo ufw allow 8765
```

**C. Verify Container Network**
```bash
# Should use host network
docker inspect mavlink-gps-production | grep NetworkMode
# Should show: "NetworkMode": "host"
```

---

### 5. ❌ GPS Has Fix but Wrong Location

#### Symptoms
- GPS shows coordinates but they're wrong
- Location jumping around

#### Solutions

**A. Wait for Better Fix**
- Need at least 6-8 satellites for good accuracy
- First fix is often inaccurate
- Wait 2-3 minutes for stabilization

**B. Check Antenna Placement**
- Here3 GPS needs clear sky view
- Keep away from metal objects
- Mount at highest point of vehicle

**C. Check for Interference**
- Move away from power lines
- Avoid indoor testing
- Turn off nearby electronics

---

## Advanced Debugging

### Check MAVLink Messages Manually
```python
from pymavlink import mavutil

# Connect to Orange Cube
master = mavutil.mavlink_connection('/dev/ttyTHS1', baud=115200)
master.wait_heartbeat()
print(f"Connected to system {master.target_system}")

# Request GPS stream
master.mav.request_data_stream_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

# Print all messages
while True:
    msg = master.recv_match(blocking=False)
    if msg:
        print(msg.get_type())
```

### Monitor System Resources
```bash
# CPU and Memory
htop

# Disk space
df -h

# Network
ifconfig

# USB devices
lsusb

# Serial devices
dmesg | grep tty
```

### Complete Reset
```bash
# Stop everything
docker stop $(docker ps -aq)
docker system prune -a

# Reinstall
sudo ./deploy.sh --uninstall
sudo reboot
# After reboot:
sudo ./deploy.sh
```

---

## Error Messages Explained

| Error | Meaning | Solution |
|-------|---------|----------|
| `No heartbeat received` | Orange Cube not responding | Check power and serial connection |
| `Permission denied: /dev/ttyTHS1` | No serial port access | Run: `sudo usermod -aG dialout $USER` |
| `No module named 'pymavlink'` | Missing Python package | Run: `pip3 install pymavlink` |
| `Fix type: 0` | No GPS signal | Move GPS outside |
| `docker: command not found` | Docker not installed | Run deployment script again |
| `Connection refused :8765` | Foxglove bridge not running | Restart container |

---

## Still Not Working?

### Collect Debug Information
```bash
# Create debug report
./deploy.sh --diagnose > debug_report.txt 2>&1
docker logs mavlink-gps-production >> debug_report.txt 2>&1
python3 test_gps.py >> debug_report.txt 2>&1
```

### Check GitHub Issues
https://github.com/novitai/mavlink_gps_bridge/issues

### Contact Support
Include:
1. Debug report (above)
2. Hardware setup (Orange Cube version, GPS model)
3. Error messages
4. What you've already tried

---

## Prevention Tips

1. **Always** configure Orange Cube parameters first
2. **Test** with `python3 test_gps.py` before Docker
3. **Wait** 2-3 minutes for GPS fix
4. **Use** outdoor testing for initial setup
5. **Check** cables and connections regularly
6. **Monitor** with `docker logs -f mavlink-gps-production`

---

*Last Updated: September 2025*