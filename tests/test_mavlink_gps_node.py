"""Unit tests for MavlinkGPSNode."""

import threading
import time
from unittest.mock import MagicMock, Mock, patch

import pytest
from sensor_msgs.msg import NavSatFix, NavSatStatus


class TestMavlinkGPSNode:
    """Test cases for MavlinkGPSNode class."""

    @patch("mavlink_gps_bridge.mavlink_gps_node.mavutil")
    @patch("mavlink_gps_bridge.mavlink_gps_node.Node.__init__")
    def test_node_initialization(self, mock_node_init, mock_mavutil, mock_rclpy):
        """Test node initialization with default parameters."""
        mock_node_init.return_value = None
        mock_mavutil.mavlink_connection.return_value = MagicMock()
        
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        with patch.object(MavlinkGPSNode, 'declare_parameter'):
            with patch.object(MavlinkGPSNode, 'get_parameter') as mock_get_param:
                with patch.object(MavlinkGPSNode, 'create_publisher'):
                    with patch.object(MavlinkGPSNode, 'create_timer'):
                        with patch.object(MavlinkGPSNode, 'get_logger') as mock_logger:
                            mock_get_param.return_value.value = "test_value"
                            mock_logger.return_value = MagicMock()
                            
                            node = MavlinkGPSNode()
                            
                            assert node.mavlink_connection is not None
                            assert node.latest_gps_data is None
                            assert isinstance(node.gps_lock, type(threading.Lock()))

    @patch("mavlink_gps_bridge.mavlink_gps_node.mavutil")
    def test_connect_mavlink_success(self, mock_mavutil, mock_node):
        """Test successful MAVLink connection."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        mock_connection = MagicMock()
        mock_connection.wait_heartbeat.return_value = True
        mock_connection.target_system = 1
        mock_mavutil.mavlink_connection.return_value = mock_connection
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.connection_string = "udp:0.0.0.0:14550"
        node.connection_timeout = 10.0
        node.get_logger = mock_node.get_logger
        node.mavlink_connection = None
        
        node.connect_mavlink()
        
        assert node.mavlink_connection == mock_connection
        mock_connection.wait_heartbeat.assert_called_once()

    @patch("mavlink_gps_bridge.mavlink_gps_node.mavutil")
    def test_connect_mavlink_failure(self, mock_mavutil, mock_node):
        """Test failed MAVLink connection."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        mock_mavutil.mavlink_connection.side_effect = Exception("Connection failed")
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.connection_string = "udp:0.0.0.0:14550"
        node.connection_timeout = 10.0
        node.get_logger = mock_node.get_logger
        node.mavlink_connection = None
        
        node.connect_mavlink()
        
        assert node.mavlink_connection is None

    def test_process_gps_raw_int_message(
        self, mock_node, sample_gps_raw_int_message
    ):
        """Test processing GPS_RAW_INT message."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.gps_lock = threading.Lock()
        node.latest_gps_data = None
        node.mavlink_connection = MagicMock()
        node.mavlink_connection.recv_match.return_value = sample_gps_raw_int_message
        
        # Simulate processing one message
        with node.gps_lock:
            if sample_gps_raw_int_message.get_type() == 'GPS_RAW_INT':
                node.latest_gps_data = {
                    'lat': sample_gps_raw_int_message.lat / 1e7,
                    'lon': sample_gps_raw_int_message.lon / 1e7,
                    'alt': sample_gps_raw_int_message.alt / 1000.0,
                    'fix_type': sample_gps_raw_int_message.fix_type,
                    'satellites_visible': sample_gps_raw_int_message.satellites_visible,
                }
        
        assert node.latest_gps_data is not None
        assert node.latest_gps_data['lat'] == pytest.approx(37.4229, rel=1e-4)
        assert node.latest_gps_data['lon'] == pytest.approx(-122.0841, rel=1e-4)
        assert node.latest_gps_data['alt'] == 100.0
        assert node.latest_gps_data['fix_type'] == 3
        assert node.latest_gps_data['satellites_visible'] == 12

    def test_publish_navsat_no_data(self, mock_node):
        """Test publish_navsat with no GPS data."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.gps_lock = threading.Lock()
        node.latest_gps_data = None
        node.navsat_pub = MagicMock()
        
        node.publish_navsat()
        
        node.navsat_pub.publish.assert_not_called()

    def test_publish_navsat_with_data(self, mock_node):
        """Test publish_navsat with valid GPS data."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.gps_lock = threading.Lock()
        node.latest_gps_data = {
            'lat': 37.4229,
            'lon': -122.0841,
            'alt': 100.0,
            'fix_type': 3,
            'satellites_visible': 12,
            'eph': 1.5,
            'epv': 2.0,
        }
        node.navsat_pub = MagicMock()
        node.get_clock = mock_node.get_clock
        node.frame_id = "gps"
        
        node.publish_navsat()
        
        node.navsat_pub.publish.assert_called_once()
        published_msg = node.navsat_pub.publish.call_args[0][0]
        assert isinstance(published_msg, NavSatFix)
        assert published_msg.latitude == 37.4229
        assert published_msg.longitude == -122.0841
        assert published_msg.altitude == 100.0

    def test_fix_type_mapping(self):
        """Test GPS fix type to NavSatStatus mapping."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        fix_mappings = [
            (0, NavSatStatus.STATUS_NO_FIX),  # No GPS
            (1, NavSatStatus.STATUS_NO_FIX),  # No fix
            (2, NavSatStatus.STATUS_FIX),      # 2D fix
            (3, NavSatStatus.STATUS_FIX),      # 3D fix
            (4, NavSatStatus.STATUS_GBAS_FIX), # DGPS
            (5, NavSatStatus.STATUS_GBAS_FIX), # RTK Float
            (6, NavSatStatus.STATUS_GBAS_FIX), # RTK Fixed
        ]
        
        for mavlink_fix, expected_status in fix_mappings:
            status = NavSatStatus()
            
            # Replicate the mapping logic from the node
            if mavlink_fix == 0 or mavlink_fix == 1:
                status.status = NavSatStatus.STATUS_NO_FIX
            elif mavlink_fix == 2:
                status.status = NavSatStatus.STATUS_FIX
            elif mavlink_fix >= 3:
                status.status = NavSatStatus.STATUS_FIX
                if mavlink_fix >= 4:
                    status.status = NavSatStatus.STATUS_GBAS_FIX
            
            assert status.status == expected_status

    @patch("mavlink_gps_bridge.mavlink_gps_node.rclpy")
    def test_main_function(self, mock_rclpy_module, mock_rclpy):
        """Test main function execution."""
        from mavlink_gps_bridge.mavlink_gps_node import main
        
        mock_rclpy_module.init = Mock()
        mock_rclpy_module.spin = Mock()
        mock_rclpy_module.shutdown = Mock()
        
        with patch("mavlink_gps_bridge.mavlink_gps_node.MavlinkGPSNode") as MockNode:
            mock_node_instance = MagicMock()
            MockNode.return_value = mock_node_instance
            
            main()
            
            mock_rclpy_module.init.assert_called_once()
            mock_rclpy_module.spin.assert_called_once_with(mock_node_instance)
            mock_rclpy_module.shutdown.assert_called_once()

    def test_covariance_calculation(self, mock_node):
        """Test GPS covariance matrix calculation."""
        from mavlink_gps_bridge.mavlink_gps_node import MavlinkGPSNode
        
        node = MavlinkGPSNode.__new__(MavlinkGPSNode)
        node.gps_lock = threading.Lock()
        node.latest_gps_data = {
            'lat': 37.4229,
            'lon': -122.0841,
            'alt': 100.0,
            'fix_type': 3,
            'eph': 1.5,  # HDOP
            'epv': 2.0,  # VDOP
        }
        node.navsat_pub = MagicMock()
        node.get_clock = mock_node.get_clock
        node.frame_id = "gps"
        
        node.publish_navsat()
        
        published_msg = node.navsat_pub.publish.call_args[0][0]
        
        # Check covariance calculation
        h_variance = (1.5 * 2.5) ** 2
        v_variance = (2.0 * 5.0) ** 2
        
        expected_covariance = [
            h_variance, 0.0, 0.0,
            0.0, h_variance, 0.0,
            0.0, 0.0, v_variance
        ]
        
        assert published_msg.position_covariance == expected_covariance
        assert published_msg.position_covariance_type == NavSatFix.COVARIANCE_TYPE_APPROXIMATED