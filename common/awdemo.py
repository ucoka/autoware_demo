"""Helpers for driving Autoware from a demo script (runs inside the container)."""

import math
import sys
import time
import uuid

import rclpy
from autoware_adapi_v1_msgs.msg import (
    LocalizationInitializationState,
    OperationModeState,
    RouteState,
)
from autoware_adapi_v1_msgs.srv import (
    ChangeOperationMode,
    ClearRoute,
    InitializeLocalization,
    SetRoutePoints,
)
from autoware_perception_msgs.msg import ObjectClassification, Shape
from autoware_planning_msgs.msg import Trajectory
from autoware_simulation_msgs.msg import SimulatedObject
from geometry_msgs.msg import Pose, PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
from rclpy.qos import DurabilityPolicy, QoSProfile

# label, shape, (length, width, height) [m]
OBJECT_TYPES = {
    "pedestrian": (ObjectClassification.PEDESTRIAN, Shape.CYLINDER, (0.6, 0.6, 2.0)),
    "car": (ObjectClassification.CAR, Shape.BOUNDING_BOX, (4.0, 1.8, 2.0)),
}


def make_pose(x, y, z, yaw):
    pose = Pose()
    pose.position.x, pose.position.y, pose.position.z = x, y, z
    pose.orientation.z, pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    return pose


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


class Demo:
    def __init__(self):
        rclpy.init()
        self.node = rclpy.create_node("autoware_demo")
        self.route = self.mode = self.localization = self.odom = self.trajectory = None
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        for attr, msg, topic, qos in (
            ("route", RouteState, "/api/routing/state", latched),
            ("mode", OperationModeState, "/api/operation_mode/state", latched),
            ("localization", LocalizationInitializationState,
             "/api/localization/initialization_state", latched),
            ("odom", Odometry, "/localization/kinematic_state", 1),
            ("trajectory", Trajectory, "/planning/trajectory", 1),
        ):
            self.node.create_subscription(
                msg, topic, lambda m, a=attr: setattr(self, a, m), qos)
        self.objects = self.node.create_publisher(
            SimulatedObject, "/simulation/dummy_perception_publisher/object_info", 10)

    # -- basics ---------------------------------------------------------------
    def wait(self, condition, timeout):
        """Process messages until condition() is true. Returns False on timeout."""
        end = time.time() + timeout
        while time.time() < end:
            rclpy.spin_once(self.node, timeout_sec=0.1)
            if condition():
                return True
        return False

    def sleep(self, seconds):
        self.wait(lambda: False, seconds)

    def require(self, what, condition, timeout):
        if not self.wait(condition, timeout):
            sys.exit(f"FAILED: {what}")
        print(f"ok: {what}", flush=True)

    def call(self, srv, name, request):
        client = self.node.create_client(srv, name)
        if not client.wait_for_service(10):
            sys.exit(f"FAILED: no service {name} (is the simulator ready?)")
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self.node, future, timeout_sec=15)
        status = future.result().status if future.result() else None
        if status is None or not status.success:
            sys.exit(f"FAILED: {name}: {status.message if status else 'timeout'}")

    # -- vehicle --------------------------------------------------------------
    @property
    def position(self):
        return self.odom.pose.pose.position

    @property
    def speed(self):
        return self.odom.twist.twist.linear.x

    @property
    def arrived(self):
        return self.route.state == RouteState.ARRIVED

    def stop_and_clear(self):
        """Forget the previous route and obstacles, whatever state they are in."""
        self.require("simulator is running", lambda: self.mode, 15)
        self.clear_objects()
        # The routing state is not published until the vehicle is placed for the first time
        if self.wait(lambda: self.route, 2) and self.route.state in (RouteState.SET, RouteState.ARRIVED, RouteState.CHANGING):
            self.call(ChangeOperationMode, "/api/operation_mode/change_to_stop",
                      ChangeOperationMode.Request())
            self.call(ClearRoute, "/api/routing/clear_route", ClearRoute.Request())

    def place_vehicle(self, pose):
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = "map"
        msg.header.stamp = self.node.get_clock().now().to_msg()
        msg.pose.pose = pose
        msg.pose.covariance[0] = msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.07
        self.call(InitializeLocalization, "/api/localization/initialize",
                  InitializeLocalization.Request(pose=[msg]))
        self.require("vehicle is at the start", lambda: (
            self.localization and self.odom
            and self.localization.state == LocalizationInitializationState.INITIALIZED
            and distance(self.position, pose.position) < 1.0), 15)
        # The planner must see the new position too, or the route starts from the old one
        self.sleep(2)

    def set_goal(self, pose):
        self.require("planner accepts a route",
                     lambda: self.route and self.route.state == RouteState.UNSET, 15)
        request = SetRoutePoints.Request(goal=pose)
        request.header.frame_id = "map"
        request.header.stamp = self.node.get_clock().now().to_msg()
        self.call(SetRoutePoints, "/api/routing/set_route_points", request)
        self.trajectory = None
        self.require("trajectory starts at the vehicle", self._trajectory_is_fresh, 20)
        self.sleep(2)

    def _trajectory_is_fresh(self):
        points = self.trajectory.points if self.trajectory else []
        return (any(distance(p.pose.position, self.position) < 2.0 for p in points)
                and max(p.longitudinal_velocity_mps for p in points) > 1.0)

    def start_driving(self):
        self.require("autonomous mode is available",
                     lambda: self.mode.is_autonomous_mode_available, 15)
        self.call(ChangeOperationMode, "/api/operation_mode/change_to_autonomous",
                  ChangeOperationMode.Request())

    # -- obstacles ------------------------------------------------------------
    def _publish_object(self, msg):
        self.require("obstacle simulator is connected",
                     lambda: self.objects.get_subscription_count() > 0, 10)
        msg.header.frame_id = "map"
        msg.header.stamp = self.node.get_clock().now().to_msg()
        self.objects.publish(msg)
        self.sleep(0.5)

    def add_object(self, kind, pose):
        """Place a stationary object. Returns an id for remove_object()."""
        label, shape, size = OBJECT_TYPES[kind]
        msg = SimulatedObject(action=SimulatedObject.ADD)
        msg.id.uuid = list(uuid.uuid4().bytes)
        msg.initial_state.pose_covariance.pose = pose
        for i, variance in ((0, 0.0009), (7, 0.0009), (14, 0.0009), (35, 0.0076)):
            msg.initial_state.pose_covariance.covariance[i] = variance
        msg.classification.label, msg.classification.probability = label, 1.0
        msg.shape.type = shape
        msg.shape.dimensions.x, msg.shape.dimensions.y, msg.shape.dimensions.z = size
        self._publish_object(msg)
        return msg.id

    def remove_object(self, object_id):
        self._publish_object(SimulatedObject(action=SimulatedObject.DELETE, id=object_id))

    def clear_objects(self):
        self._publish_object(SimulatedObject(action=SimulatedObject.DELETE_ALL))
