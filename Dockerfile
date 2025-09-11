# Multi-stage build for MAVLink GPS Bridge
FROM ros:humble AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /ws

# Copy package files
COPY . src/mavlink_gps_bridge/

# Install Python dependencies
RUN pip3 install --no-cache-dir pymavlink

# Build ROS2 package
RUN . /opt/ros/humble/setup.sh && \
    colcon build --packages-select mavlink_gps_bridge

# Runtime stage
FROM ros:humble-ros-base

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip3 install --no-cache-dir pymavlink

# Copy built package from builder
COPY --from=builder /ws/install /ws/install

# Set working directory
WORKDIR /ws

# Source ROS2 and package
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc && \
    echo "source /ws/install/setup.bash" >> ~/.bashrc

# Default environment variables
ENV ROS_DOMAIN_ID=0
ENV CONNECTION_STRING="udp:0.0.0.0:14550"

# Entry point
ENTRYPOINT ["/bin/bash", "-c", "source /opt/ros/humble/setup.bash && source /ws/install/setup.bash && exec $@", "--"]

# Default command
CMD ["ros2", "launch", "mavlink_gps_bridge", "mavlink_gps.launch.py"]