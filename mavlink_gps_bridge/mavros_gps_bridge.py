#!/usr/bin/env python3
"""
Minimal MAVROS-based GPS Bridge
Subscribes to MAVROS GPS data and republishes to custom topic
< 500 LOC as requested
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from geometry_msgs.msg import TwistStamped
from std_msgs.msg import UInt32


class MavrosGpsBridge(Node):
    def __init__(self):
        super().__init__('mavros_gps_bridge')
        
        # Parameters
        self.declare_parameter('mavros_ns', '/mavros')
        self.declare_parameter('output_topic', '/gps/fix')
        self.declare_parameter('output_vel_topic', '/gps/vel')
        self.declare_parameter('output_sat_topic', '/gps/satellites')
        
        mavros_ns = self.get_parameter('mavros_ns').value
        output_topic = self.get_parameter('output_topic').value
        output_vel_topic = self.get_parameter('output_vel_topic').value
        output_sat_topic = self.get_parameter('output_sat_topic').value
        
        # Publishers
        self.gps_pub = self.create_publisher(NavSatFix, output_topic, 10)
        self.vel_pub = self.create_publisher(TwistStamped, output_vel_topic, 10)
        self.sat_pub = self.create_publisher(UInt32, output_sat_topic, 10)
        
        # Subscribers to MAVROS topics
        self.create_subscription(
            NavSatFix,
            f'{mavros_ns}/global_position/raw/fix',
            self.gps_callback,
            10
        )
        
        self.create_subscription(
            TwistStamped,
            f'{mavros_ns}/global_position/raw/gps_vel',
            self.vel_callback,
            10
        )
        
        self.create_subscription(
            UInt32,
            f'{mavros_ns}/global_position/raw/satellites',
            self.sat_callback,
            10
        )
        
        self.get_logger().info(
            f'MAVROS GPS Bridge started\n'
            f'  Input: {mavros_ns}/global_position/raw/*\n'
            f'  Output: {output_topic}, {output_vel_topic}, {output_sat_topic}'
        )
        
        # Message counter for diagnostics
        self.msg_count = 0
        self.create_timer(10.0, self.log_stats)
    
    def gps_callback(self, msg: NavSatFix):
        """Relay GPS fix from MAVROS"""
        self.gps_pub.publish(msg)
        self.msg_count += 1
    
    def vel_callback(self, msg: TwistStamped):
        """Relay GPS velocity from MAVROS"""
        self.vel_pub.publish(msg)
    
    def sat_callback(self, msg: UInt32):
        """Relay satellite count from MAVROS"""
        self.sat_pub.publish(msg)
    
    def log_stats(self):
        """Log statistics every 10 seconds"""
        self.get_logger().info(f'GPS messages relayed: {self.msg_count}')


def main(args=None):
    rclpy.init(args=args)
    node = MavrosGpsBridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
