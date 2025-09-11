#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix, NavSatStatus
from std_msgs.msg import Header
from pymavlink import mavutil
import threading
import time


class MavlinkGPSNode(Node):
    def __init__(self):
        super().__init__('mavlink_gps_node')
        
        # Declare parameters
        self.declare_parameter('connection_string', 'udp:0.0.0.0:14550')
        self.declare_parameter('connection_timeout', 10.0)
        self.declare_parameter('publish_rate', 10.0)
        self.declare_parameter('frame_id', 'gps')
        
        # Get parameters
        self.connection_string = self.get_parameter('connection_string').value
        self.connection_timeout = self.get_parameter('connection_timeout').value
        self.publish_rate = self.get_parameter('publish_rate').value
        self.frame_id = self.get_parameter('frame_id').value
        
        # Create publisher
        self.navsat_pub = self.create_publisher(NavSatFix, 'gps/fix', 10)
        
        # MAVLink connection
        self.mavlink_connection = None
        self.latest_gps_data = None
        self.gps_lock = threading.Lock()
        
        # Connect to MAVLink
        self.connect_mavlink()
        
        # Start MAVLink receiver thread
        self.receiver_thread = threading.Thread(target=self.mavlink_receiver)
        self.receiver_thread.daemon = True
        self.receiver_thread.start()
        
        # Create timer for publishing
        timer_period = 1.0 / self.publish_rate
        self.timer = self.create_timer(timer_period, self.publish_navsat)
        
        self.get_logger().info(f'MAVLink GPS Node started. Listening on {self.connection_string}')

    def connect_mavlink(self):
        try:
            self.get_logger().info(f'Connecting to MAVLink on {self.connection_string}...')
            self.mavlink_connection = mavutil.mavlink_connection(
                self.connection_string,
                timeout=self.connection_timeout
            )
            
            # Wait for heartbeat
            self.get_logger().info('Waiting for MAVLink heartbeat...')
            self.mavlink_connection.wait_heartbeat(timeout=self.connection_timeout)
            self.get_logger().info(f'Heartbeat received from system {self.mavlink_connection.target_system}')
            
        except Exception as e:
            self.get_logger().error(f'Failed to connect to MAVLink: {e}')
            self.mavlink_connection = None

    def mavlink_receiver(self):
        while rclpy.ok():
            if self.mavlink_connection is None:
                time.sleep(1)
                self.connect_mavlink()
                continue
                
            try:
                msg = self.mavlink_connection.recv_match(blocking=True, timeout=1.0)
                
                if msg is None:
                    continue
                
                # Process GPS_RAW_INT message (GPS position)
                if msg.get_type() == 'GPS_RAW_INT':
                    with self.gps_lock:
                        self.latest_gps_data = {
                            'lat': msg.lat / 1e7,  # Convert from degE7 to degrees
                            'lon': msg.lon / 1e7,  # Convert from degE7 to degrees
                            'alt': msg.alt / 1000.0,  # Convert from mm to meters
                            'fix_type': msg.fix_type,
                            'satellites_visible': msg.satellites_visible,
                            'eph': msg.eph / 100.0 if hasattr(msg, 'eph') else 0.0,  # HDOP * 100
                            'epv': msg.epv / 100.0 if hasattr(msg, 'epv') else 0.0,  # VDOP * 100
                            'vel': msg.vel / 100.0 if hasattr(msg, 'vel') else 0.0,  # Ground speed cm/s to m/s
                            'cog': msg.cog / 100.0 if hasattr(msg, 'cog') else 0.0,  # Course over ground cdeg to deg
                            'time_usec': msg.time_usec if hasattr(msg, 'time_usec') else 0
                        }
                        
                # Alternative: Process GLOBAL_POSITION_INT message
                elif msg.get_type() == 'GLOBAL_POSITION_INT':
                    with self.gps_lock:
                        if self.latest_gps_data is None:
                            self.latest_gps_data = {}
                        self.latest_gps_data.update({
                            'lat': msg.lat / 1e7,
                            'lon': msg.lon / 1e7,
                            'alt': msg.alt / 1000.0,  # Convert from mm to meters
                            'relative_alt': msg.relative_alt / 1000.0 if hasattr(msg, 'relative_alt') else 0.0
                        })
                        
            except Exception as e:
                self.get_logger().error(f'Error receiving MAVLink message: {e}')
                time.sleep(0.1)

    def publish_navsat(self):
        with self.gps_lock:
            if self.latest_gps_data is None:
                return
                
            gps_data = self.latest_gps_data.copy()
        
        # Create NavSatFix message
        navsat_msg = NavSatFix()
        
        # Set header
        navsat_msg.header = Header()
        navsat_msg.header.stamp = self.get_clock().now().to_msg()
        navsat_msg.header.frame_id = self.frame_id
        
        # Set GPS status
        navsat_msg.status = NavSatStatus()
        
        # Map MAVLink fix type to NavSatStatus
        fix_type = gps_data.get('fix_type', 0)
        if fix_type == 0 or fix_type == 1:  # No GPS or no fix
            navsat_msg.status.status = NavSatStatus.STATUS_NO_FIX
        elif fix_type == 2:  # 2D fix
            navsat_msg.status.status = NavSatStatus.STATUS_FIX
        elif fix_type >= 3:  # 3D fix or better
            navsat_msg.status.status = NavSatStatus.STATUS_FIX
            if fix_type == 4:  # DGPS
                navsat_msg.status.status = NavSatStatus.STATUS_GBAS_FIX
            elif fix_type == 5:  # RTK Float
                navsat_msg.status.status = NavSatStatus.STATUS_GBAS_FIX
            elif fix_type == 6:  # RTK Fixed
                navsat_msg.status.status = NavSatStatus.STATUS_GBAS_FIX
        
        navsat_msg.status.service = NavSatStatus.SERVICE_GPS
        
        # Set position
        navsat_msg.latitude = gps_data.get('lat', 0.0)
        navsat_msg.longitude = gps_data.get('lon', 0.0)
        navsat_msg.altitude = gps_data.get('alt', 0.0)
        
        # Set covariance (using HDOP and VDOP if available)
        # Covariance matrix is 3x3, stored as a 9-element array in row-major order
        hdop = gps_data.get('eph', 1.0)
        vdop = gps_data.get('epv', 1.0)
        
        # Simple covariance estimation based on DOP values
        # These are rough estimates - adjust based on your GPS accuracy requirements
        h_variance = (hdop * 2.5) ** 2  # Horizontal variance in meters^2
        v_variance = (vdop * 5.0) ** 2  # Vertical variance in meters^2
        
        navsat_msg.position_covariance = [
            h_variance, 0.0, 0.0,
            0.0, h_variance, 0.0,
            0.0, 0.0, v_variance
        ]
        navsat_msg.position_covariance_type = NavSatFix.COVARIANCE_TYPE_APPROXIMATED
        
        # Publish the message
        self.navsat_pub.publish(navsat_msg)
        
        # Log GPS info periodically
        if hasattr(self, '_last_log_time'):
            if time.time() - self._last_log_time > 5.0:  # Log every 5 seconds
                self.log_gps_status(gps_data, fix_type)
                self._last_log_time = time.time()
        else:
            self._last_log_time = time.time()
            self.log_gps_status(gps_data, fix_type)
    
    def log_gps_status(self, gps_data, fix_type):
        fix_type_str = {
            0: 'No GPS',
            1: 'No Fix',
            2: '2D Fix',
            3: '3D Fix',
            4: 'DGPS',
            5: 'RTK Float',
            6: 'RTK Fixed'
        }.get(fix_type, 'Unknown')
        
        self.get_logger().info(
            f'GPS Status: {fix_type_str}, '
            f'Lat: {gps_data.get("lat", 0.0):.7f}, '
            f'Lon: {gps_data.get("lon", 0.0):.7f}, '
            f'Alt: {gps_data.get("alt", 0.0):.2f}m, '
            f'Sats: {gps_data.get("satellites_visible", 0)}'
        )


def main(args=None):
    rclpy.init(args=args)
    
    try:
        node = MavlinkGPSNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()


if __name__ == '__main__':
    main()