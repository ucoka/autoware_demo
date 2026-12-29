"""Record the Diffusion Planner's timing for a number of seconds (runs in the container)."""

import sys
import time

import rclpy
from autoware_internal_debug_msgs.msg import Float64Stamped
from autoware_planning_msgs.msg import Trajectory
from std_msgs.msg import Float64

DEBUG = "/planning/trajectory_generator/neural_network_based_planner/diffusion_planner_node/debug/"


def summary(name, values, unit):
    if not values:
        print(f"{name}: no data (is a route set?)")
        return
    v = sorted(values)
    print(f"{name}: median {v[len(v) // 2]:.1f}  95% {v[int(len(v) * 0.95)]:.1f}  "
          f"max {v[-1]:.1f} {unit}  (n={len(v)})")


seconds = float(sys.argv[1])
rclpy.init()
node = rclpy.create_node("diffusion_planner_measure")
inference, processing, arrivals = [], [], []
node.create_subscription(
    Float64, DEBUG + "inference_time_ms", lambda m: inference.append(m.data), 10)
node.create_subscription(
    Float64Stamped, DEBUG + "processing_time_ms", lambda m: processing.append(m.data), 10)
node.create_subscription(
    Trajectory, "/planning/trajectory", lambda m: arrivals.append(time.monotonic()), 10)
end = time.monotonic() + seconds
while time.monotonic() < end:
    rclpy.spin_once(node, timeout_sec=0.1)
summary("inference time ", inference, "ms")
summary("processing time", processing, "ms")
summary("trajectory gap ", [(b - a) * 1000 for a, b in zip(arrivals, arrivals[1:])], "ms")
