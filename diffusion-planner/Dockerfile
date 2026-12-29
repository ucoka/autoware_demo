# The runtime image lacks demo_nodes_cpp, which the Diffusion Planner launch file needs
FROM ghcr.io/autowarefoundation/autoware:universe-cuda-jazzy-2.1.1
RUN apt-get update \
    && apt-get install -y --no-install-recommends ros-jazzy-demo-nodes-cpp \
    && rm -rf /var/lib/apt/lists/*
