# The runtime image lacks demo_nodes_cpp, which the Diffusion Planner launch file needs
FROM ghcr.io/autowarefoundation/autoware:universe-cuda-jazzy-2.1.1
RUN apt-get update \
    && apt-get install -y --no-install-recommends ros-jazzy-demo-nodes-cpp \
    && rm -rf /var/lib/apt/lists/*

# The controller holds the vehicle while the end of the trajectory moves by more than 0.3 m within
# 1 s. The AI planner's trajectory nearly always does, so the start was delayed by up to a minute.
RUN f=/opt/autoware/autoware_control_config/share/autoware_control_config/config/trajectory_follower/longitudinal/pid.param.yaml \
    && sed -i 's/\(enable_keep_stopped_until_steer_convergence:\) true/\1 false/' "$f" \
    && grep -q 'enable_keep_stopped_until_steer_convergence: false' "$f"
