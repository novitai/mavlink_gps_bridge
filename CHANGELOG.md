# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial MAVLink GPS to ROS2 NavSatFix bridge implementation
- Support for UDP, Serial, and TCP MAVLink connections
- Automatic reconnection on connection loss
- GPS fix type mapping (2D, 3D, DGPS, RTK)
- Covariance estimation based on HDOP/VDOP
- Thread-safe GPS data handling
- Configurable connection parameters via launch file
- Comprehensive unit tests with pytest
- CI/CD pipeline with GitHub Actions
- Pre-commit hooks for code quality
- Professional documentation and contribution guidelines
- Docker support for containerized deployment
- Multiple Python version support (3.8-3.11)

### Security
- Added Bandit security scanning
- Implemented Trivy vulnerability scanning in CI

## [0.1.0] - 2024-01-XX

### Added
- First official release
- Core functionality for MAVLink GPS bridging
- ROS2 Humble compatibility
- Basic documentation and examples

[Unreleased]: https://github.com/Gozgur/mavlink_gps_bridge/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Gozgur/mavlink_gps_bridge/releases/tag/v0.1.0