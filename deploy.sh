#!/bin/bash
# MAVLink GPS Bridge - One-Click Deployment Script
# For partner companies with limited programming experience
# Version: 1.0.0

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=================================${NC}"
echo -e "${GREEN} MAVLink GPS Bridge Deployment  ${NC}"
echo -e "${GREEN}=================================${NC}"

# Function to print colored messages
log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check if running with sudo (needed for Docker)
if [ "$EUID" -ne 0 ]; then 
    log_error "Please run with sudo: sudo ./deploy.sh"
    exit 1
fi

# Test if a port has MAVLink/Orange Cube
test_mavlink_port() {
    local port=$1
    local baud=${2:-115200}
    
    # Try to get MAVLink heartbeat using Python (more reliable)
    python3 -c "
import sys
try:
    from pymavlink import mavutil
    m = mavutil.mavlink_connection('$port', baud=$baud)
    m.wait_heartbeat(timeout=2)
    print('MAVLINK_FOUND')
    sys.exit(0)
except:
    sys.exit(1)
" 2>/dev/null
    
    return $?
}

# Detect serial port
detect_serial_port() {
    log_info "Detecting serial port with Orange Cube..."
    
    # Collect all potential ports
    local all_ports=""
    for port in /dev/ttyTHS* /dev/ttyUSB* /dev/ttyACM*; do
        if [ -e "$port" ]; then
            all_ports="$all_ports $port"
        fi
    done
    
    if [ -z "$all_ports" ]; then
        log_error "No serial ports found! Please connect Orange Cube."
        exit 1
    fi
    
    log_info "Found serial ports:$all_ports"
    log_info "Testing each port for MAVLink/Orange Cube..."
    
    # Test each port for MAVLink
    for port in $all_ports; do
        log_info "Testing $port..."
        
        # Try common baud rates
        for baud in 115200 57600 921600; do
            if test_mavlink_port "$port" "$baud"; then
                SERIAL_PORT="$port"
                BAUD_RATE="$baud"
                log_info "✓ Found Orange Cube on $SERIAL_PORT at $BAUD_RATE baud!"
                return 0
            fi
        done
    done
    
    # If no MAVLink found, use first available port
    log_warn "No Orange Cube detected on any port. Using first available port."
    SERIAL_PORT=$(echo $all_ports | cut -d' ' -f1)
    BAUD_RATE=115200
    log_info "Using: $SERIAL_PORT at $BAUD_RATE baud"
    log_warn "If this is wrong, specify manually: SERIAL_PORT=/dev/ttyXXX ./deploy.sh"
}

# Check Docker installation
check_docker() {
    if ! command -v docker &> /dev/null; then
        log_warn "Docker not found. Installing Docker..."
        curl -fsSL https://get.docker.com -o get-docker.sh
        sh get-docker.sh
        rm get-docker.sh
        usermod -aG docker $SUDO_USER
        log_info "Docker installed successfully!"
    else
        log_info "Docker is installed ✓"
    fi
}

# Clone repository if needed
clone_repo() {
    if [ ! -d "mavlink_gps_bridge" ]; then
        log_info "Cloning MAVLink GPS Bridge repository..."
        git clone https://github.com/novitai/mavlink_gps_bridge.git
        cd mavlink_gps_bridge
    else
        cd mavlink_gps_bridge
        log_info "Repository exists, pulling latest changes..."
        git pull
    fi
}

# Build Docker image
build_docker() {
    log_info "Building Docker image (this may take 5-10 minutes)..."
    
    # Create improved Dockerfile with pyserial fix
    cat > Dockerfile.production << 'DOCKERFILE'
FROM ros:humble

# Install dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    ros-humble-foxglove-bridge \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip3 install --no-cache-dir \
    pymavlink \
    pyserial

# Copy package
WORKDIR /ws
COPY . src/mavlink_gps_bridge/

# Build ROS2 package
RUN . /opt/ros/humble/setup.sh && \
    colcon build --packages-select mavlink_gps_bridge

# Create startup script
RUN echo '#!/bin/bash\n\
source /opt/ros/humble/setup.bash\n\
source /ws/install/setup.bash\n\
ros2 launch mavlink_gps_bridge mavlink_gps.launch.py &\n\
sleep 2\n\
ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765\n\
' > /start.sh && chmod +x /start.sh

EXPOSE 8765
CMD ["/start.sh"]
DOCKERFILE

    docker build -f Dockerfile.production -t mavlink-gps-production:latest .
    log_info "Docker image built successfully!"
}

# Deploy container
deploy_container() {
    log_info "Deploying MAVLink GPS Bridge container..."
    
    # Stop existing containers
    docker stop mavlink-gps-production 2>/dev/null || true
    docker rm mavlink-gps-production 2>/dev/null || true
    
    # Detect baud rate (try 115200 first, then 57600)
    BAUD_RATE=${BAUD_RATE:-115200}
    
    # Run container
    docker run -d \
        --name mavlink-gps-production \
        --restart unless-stopped \
        --network host \
        --device=$SERIAL_PORT \
        -e CONNECTION_STRING="$SERIAL_PORT" \
        -e BAUD_RATE="$BAUD_RATE" \
        mavlink-gps-production:latest \
        bash -c "source /opt/ros/humble/setup.bash && \
                 source /ws/install/setup.bash && \
                 ros2 launch mavlink_gps_bridge mavlink_gps.launch.py \
                     connection_string:=$SERIAL_PORT \
                     baud:=$BAUD_RATE & \
                 sleep 2 && \
                 ros2 run foxglove_bridge foxglove_bridge --ros-args -p port:=8765"
    
    log_info "Container deployed!"
}

# Verify deployment
verify_deployment() {
    log_info "Verifying deployment..."
    sleep 5
    
    if docker ps | grep -q mavlink-gps-production; then
        log_info "✓ Container is running"
        
        # Check ROS2 topics
        docker exec mavlink-gps-production bash -c \
            "source /opt/ros/humble/setup.bash && ros2 topic list" | grep -q "/gps/fix"
        
        if [ $? -eq 0 ]; then
            log_info "✓ ROS2 GPS topic is available"
        else
            log_warn "ROS2 topic not found yet (GPS may not have fix)"
        fi
        
        # Get container logs
        log_info "Container logs (last 10 lines):"
        docker logs --tail 10 mavlink-gps-production
        
    else
        log_error "Container failed to start!"
        docker logs mavlink-gps-production
        exit 1
    fi
}

# Show next steps
show_next_steps() {
    echo ""
    echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}        DEPLOYMENT SUCCESSFUL! 🎉                      ${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "${YELLOW}CRITICAL: Configure Orange Cube Parameters!${NC}"
    echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo "1. Open Mission Planner"
    echo "2. Go to: Config/Tuning → Full Parameter List"
    echo "3. Set these parameters:"
    echo "   SR1_POSITION = 10"
    echo "   SR1_RAW_SENS = 10"
    echo "   SR1_EXT_STAT = 2"
    echo "   SR1_EXTRA1 = 10"
    echo "4. Click 'Write Params'"
    echo "5. Reboot Orange Cube"
    echo ""
    echo -e "${GREEN}Access Points:${NC}"
    echo "• ROS2 Topic: /gps/fix"
    echo "• Foxglove: http://$(hostname -I | awk '{print $1}'):8765"
    echo ""
    echo -e "${GREEN}Useful Commands:${NC}"
    echo "• View GPS data:  docker exec mavlink-gps-production bash -c 'source /opt/ros/humble/setup.bash && ros2 topic echo /gps/fix'"
    echo "• Check logs:     docker logs mavlink-gps-production"
    echo "• Restart:        docker restart mavlink-gps-production"
    echo ""
}

# Handle command line arguments
case "${1:-deploy}" in
    --fix)
        log_info "Running fix mode..."
        systemctl restart docker
        deploy_container
        ;;
    --diagnose)
        log_info "Running diagnostics..."
        echo "Docker status: $(systemctl is-active docker)"
        echo "Containers: $(docker ps --format 'table {{.Names}}\t{{.Status}}')"
        echo "Serial ports: $(ls /dev/tty* | grep -E 'USB|ACM|THS')"
        docker logs --tail 50 mavlink-gps-production 2>/dev/null || echo "No container logs"
        ;;
    --uninstall)
        log_warn "Removing MAVLink GPS Bridge..."
        docker stop mavlink-gps-production 2>/dev/null || true
        docker rm mavlink-gps-production 2>/dev/null || true
        docker rmi mavlink-gps-production:latest 2>/dev/null || true
        log_info "Uninstalled successfully"
        ;;
    *)
        # Main deployment flow
        # Allow manual override via environment variable
        if [ -n "$SERIAL_PORT" ]; then
            log_info "Using manually specified port: $SERIAL_PORT"
            if [ ! -e "$SERIAL_PORT" ]; then
                log_error "Specified port $SERIAL_PORT does not exist!"
                exit 1
            fi
        else
            detect_serial_port
        fi
        
        check_docker
        clone_repo
        build_docker
        deploy_container
        verify_deployment
        show_next_steps
        ;;
esac