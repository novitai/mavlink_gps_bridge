"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import Mock, MagicMock
import rclpy
from rclpy.node import Node


@pytest.fixture
def mock_rclpy(monkeypatch):
    """Mock rclpy for testing without ROS2 runtime."""
    mock_init = Mock()
    mock_shutdown = Mock()
    mock_spin = Mock()
    mock_ok = Mock(return_value=True)
    
    monkeypatch.setattr("rclpy.init", mock_init)
    monkeypatch.setattr("rclpy.shutdown", mock_shutdown)
    monkeypatch.setattr("rclpy.spin", mock_spin)
    monkeypatch.setattr("rclpy.ok", mock_ok)
    
    return {
        "init": mock_init,
        "shutdown": mock_shutdown,
        "spin": mock_spin,
        "ok": mock_ok,
    }


@pytest.fixture
def mock_node():
    """Create a mock ROS2 node."""
    node = MagicMock(spec=Node)
    node.get_logger.return_value = MagicMock()
    node.get_clock.return_value.now.return_value.to_msg.return_value = MagicMock()
    node.create_publisher.return_value = MagicMock()
    node.create_timer.return_value = MagicMock()
    node.declare_parameter.return_value = None
    node.get_parameter.return_value.value = "test_value"
    return node


@pytest.fixture
def mock_mavlink_connection():
    """Create a mock MAVLink connection."""
    connection = MagicMock()
    connection.wait_heartbeat.return_value = True
    connection.recv_match.return_value = None
    connection.target_system = 1
    return connection


@pytest.fixture
def sample_gps_raw_int_message():
    """Sample GPS_RAW_INT MAVLink message."""
    msg = MagicMock()
    msg.get_type.return_value = "GPS_RAW_INT"
    msg.lat = 37422900  # 37.4229 degrees * 1e7
    msg.lon = -122084100  # -122.0841 degrees * 1e7
    msg.alt = 100000  # 100 meters * 1000
    msg.fix_type = 3  # 3D fix
    msg.satellites_visible = 12
    msg.eph = 150  # HDOP * 100
    msg.epv = 200  # VDOP * 100
    msg.vel = 500  # 5 m/s * 100
    msg.cog = 9000  # 90 degrees * 100
    msg.time_usec = 1234567890
    return msg


@pytest.fixture
def sample_global_position_int_message():
    """Sample GLOBAL_POSITION_INT MAVLink message."""
    msg = MagicMock()
    msg.get_type.return_value = "GLOBAL_POSITION_INT"
    msg.lat = 37422900  # 37.4229 degrees * 1e7
    msg.lon = -122084100  # -122.0841 degrees * 1e7
    msg.alt = 100000  # 100 meters * 1000
    msg.relative_alt = 50000  # 50 meters * 1000
    return msg