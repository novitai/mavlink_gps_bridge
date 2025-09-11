#!/usr/bin/env python3
"""Fake GPS MAVLink message generator for testing."""

import time
import math
from pymavlink import mavutil

def generate_fake_gps(connection_string='udp:127.0.0.1:14550'):
    """Generate fake GPS data over MAVLink."""
    
    # Create MAVLink connection (as sender)
    print(f"Starting fake GPS generator on {connection_string}...")
    mav = mavutil.mavlink_connection(connection_string, input=False)
    
    # Initial position (Istanbul coordinates)
    base_lat = 41.0082  # Istanbul latitude
    base_lon = 28.9784  # Istanbul longitude
    base_alt = 100.0    # 100 meters altitude
    
    # Movement parameters
    radius = 0.001      # Circle radius in degrees
    speed = 0.1         # Rotation speed
    
    print("Sending fake GPS data... (Ctrl+C to stop)")
    
    try:
        t = 0
        while True:
            # Generate circular movement
            lat = base_lat + radius * math.sin(t * speed)
            lon = base_lon + radius * math.cos(t * speed)
            alt = base_alt + 10 * math.sin(t * speed * 2)  # Altitude variation
            
            # Send heartbeat
            mav.mav.heartbeat_send(
                mavutil.mavlink.MAV_TYPE_QUADROTOR,
                mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA,
                0, 0, 0
            )
            
            # Send GPS_RAW_INT message
            mav.mav.gps_raw_int_send(
                time_usec=int(time.time() * 1e6),  # Timestamp in microseconds
                fix_type=3,                         # 3D fix
                lat=int(lat * 1e7),                 # Latitude in degE7
                lon=int(lon * 1e7),                 # Longitude in degE7
                alt=int(alt * 1000),                # Altitude in mm
                eph=150,                            # HDOP * 100
                epv=200,                            # VDOP * 100
                vel=500,                            # Ground speed cm/s (5 m/s)
                cog=int((t * 10) % 36000),          # Course over ground (rotating)
                satellites_visible=12,               # Number of satellites
                alt_ellipsoid=int(alt * 1000),     # Altitude above ellipsoid
                h_acc=1000,                         # Position uncertainty mm
                v_acc=1500,                         # Altitude uncertainty mm
                vel_acc=100,                        # Speed uncertainty cm/s
                hdg_acc=500                         # Heading uncertainty cdeg
            )
            
            # Send GLOBAL_POSITION_INT message
            mav.mav.global_position_int_send(
                time_boot_ms=int(time.time() * 1000) % (2**32),  # Time since boot
                lat=int(lat * 1e7),                               # Latitude
                lon=int(lon * 1e7),                               # Longitude
                alt=int(alt * 1000),                              # Altitude MSL
                relative_alt=int((alt - base_alt) * 1000),        # Altitude above home
                vx=int(100 * math.cos(t * speed)),                # X Speed cm/s
                vy=int(100 * math.sin(t * speed)),                # Y Speed cm/s
                vz=int(10 * math.cos(t * speed * 2)),             # Z Speed cm/s
                hdg=int((t * 10) % 36000)                         # Heading cdeg
            )
            
            print(f"Sent GPS: Lat={lat:.7f}, Lon={lon:.7f}, Alt={alt:.1f}m, Sats=12", end='\r')
            
            t += 0.1
            time.sleep(0.1)  # Send at 10Hz
            
    except KeyboardInterrupt:
        print("\n\nFake GPS generator stopped")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    import sys
    
    # Default to sending on localhost
    connection = sys.argv[1] if len(sys.argv) > 1 else 'udpout:127.0.0.1:14550'
    generate_fake_gps(connection)