#!/usr/bin/env python3
"""Simple MAVLink GPS test without ROS2."""

import time
from pymavlink import mavutil

def test_mavlink_gps(connection_string='udp:0.0.0.0:14550'):
    """Test MAVLink GPS reception."""
    print(f"Connecting to MAVLink on {connection_string}...")
    
    try:
        # Create MAVLink connection
        mav = mavutil.mavlink_connection(connection_string, timeout=10)
        
        print("Waiting for heartbeat...")
        mav.wait_heartbeat(timeout=10)
        print(f"Heartbeat received from system {mav.target_system}")
        
        print("\nListening for GPS messages (press Ctrl+C to stop)...")
        while True:
            msg = mav.recv_match(type=['GPS_RAW_INT', 'GLOBAL_POSITION_INT'], blocking=True, timeout=1.0)
            
            if msg:
                if msg.get_type() == 'GPS_RAW_INT':
                    lat = msg.lat / 1e7
                    lon = msg.lon / 1e7
                    alt = msg.alt / 1000.0
                    fix_type = msg.fix_type
                    satellites = msg.satellites_visible
                    
                    fix_str = {0: 'No GPS', 1: 'No Fix', 2: '2D', 3: '3D', 4: 'DGPS', 5: 'RTK Float', 6: 'RTK Fixed'}.get(fix_type, 'Unknown')
                    
                    print(f"GPS: {fix_str} | Lat: {lat:.7f} | Lon: {lon:.7f} | Alt: {alt:.2f}m | Sats: {satellites}")
                    
                elif msg.get_type() == 'GLOBAL_POSITION_INT':
                    lat = msg.lat / 1e7
                    lon = msg.lon / 1e7
                    alt = msg.alt / 1000.0
                    relative_alt = msg.relative_alt / 1000.0 if hasattr(msg, 'relative_alt') else 0
                    
                    print(f"Position: Lat: {lat:.7f} | Lon: {lon:.7f} | Alt: {alt:.2f}m | Rel Alt: {relative_alt:.2f}m")
            else:
                print(".", end="", flush=True)
                
    except KeyboardInterrupt:
        print("\n\nStopped by user")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    import sys
    
    connection = sys.argv[1] if len(sys.argv) > 1 else 'udp:0.0.0.0:14550'
    test_mavlink_gps(connection)