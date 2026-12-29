"""Drive through AWSIM's Shinjuku with Autoware: drive.py [distance in metres]"""

import math
import sys
import time

import lanelet2
from autoware_adapi_v1_msgs.msg import RouteState
from autoware_adapi_v1_msgs.srv import ChangeOperationMode, ClearRoute, SetRoutePoints
from autoware_lanelet2_extension_python.projection import MGRSProjector
from autoware_perception_msgs.msg import PredictedObjects, TrafficLightGroupArray

sys.path.insert(0, "/autoware_demo/common")
from awdemo import Demo, distance, make_pose

MAP = "/autoware_map/shinjuku-split/lanelet2_map.osm"
TIMEOUT = 300  # [s] red lights included
COLORS = {1: "red", 2: "amber", 3: "green"}


def heading(a, b):
    return math.atan2(b.y - a.y, b.x - a.x)


def turn(lane):
    line = lane.centerline
    change = heading(line[-2], line[-1]) - heading(line[0], line[1])
    return abs(math.atan2(math.sin(change), math.cos(change)))


def goal_ahead(position, yaw, wanted):
    """Follow the straightest lanes from the vehicle, and return a pose about `wanted` m ahead."""
    projector = MGRSProjector(lanelet2.io.Origin(0.0, 0.0))
    lanelet_map, _ = lanelet2.io.loadRobust(MAP, projector)
    rules = lanelet2.traffic_rules.create(lanelet2.traffic_rules.Locations.Germany,
                                          lanelet2.traffic_rules.Participants.Vehicle)
    graph = lanelet2.routing.RoutingGraph(lanelet_map, rules)
    here = lanelet2.core.BasicPoint2d(position.x, position.y)

    def misalignment(lane):
        line = lane.centerline
        near = min(range(len(line) - 1), key=lambda i: math.hypot(line[i].x - here.x, line[i].y - here.y))
        diff = heading(line[near], line[near + 1]) - yaw
        return abs(math.atan2(math.sin(diff), math.cos(diff)))

    found = [lane for d, lane in lanelet2.geometry.findNearest(lanelet_map.laneletLayer, here, 20)
             if d < 1.0 and lane.attributes["subtype"] == "road" and misalignment(lane) < 0.6]
    if not found:
        sys.exit("FAILED: the vehicle is not on a road")
    lane = min(found, key=misalignment)

    travelled, best, visited = None, None, set()
    while lane.id not in visited:
        visited.add(lane.id)
        line = list(lane.centerline)
        if travelled is None:
            near = min(range(len(line)), key=lambda i: math.hypot(line[i].x - here.x, line[i].y - here.y))
            line, travelled = line[near:], 0.0
        for a, b in zip(line, line[1:]):
            travelled += math.hypot(b.x - a.x, b.y - a.y)
            # Not inside a crossing
            if "turn_direction" not in lane.attributes:
                best = (travelled, make_pose(b.x, b.y, b.z, heading(a, b)))
            if travelled >= wanted and best and best[0] == travelled:
                return best
        following = graph.following(lane)
        if not following:
            break
        lane = min(following, key=turn)
    if best is None:
        sys.exit("FAILED: no road ahead")
    return best


def main():
    wanted = float(sys.argv[1]) if len(sys.argv) > 1 else 200.0
    demo = Demo()
    seen = {}
    for name, msg, topic in (
            ("objects", PredictedObjects, "/perception/object_recognition/objects"),
            ("lights", TrafficLightGroupArray, "/perception/traffic_light_recognition/traffic_signals")):
        demo.node.create_subscription(msg, topic, lambda m, n=name: seen.__setitem__(n, m), 1)

    demo.require("Autoware is running", lambda: demo.mode and demo.route, 20)
    demo.require("Autoware knows where the vehicle is", lambda: demo.odom, 20)
    if demo.route.state != RouteState.UNSET:
        demo.call(ChangeOperationMode, "/api/operation_mode/change_to_stop", ChangeOperationMode.Request())
        demo.call(ClearRoute, "/api/routing/clear_route", ClearRoute.Request())
        demo.require("previous route is cleared", lambda: demo.route.state == RouteState.UNSET, 15)

    q = demo.odom.pose.pose.orientation
    length, goal = goal_ahead(demo.position, 2 * math.atan2(q.z, q.w), wanted)
    print(f"goal: {length:.0f} m ahead", flush=True)
    request = SetRoutePoints.Request(goal=goal)
    request.header.frame_id = "map"
    demo.call(SetRoutePoints, "/api/routing/set_route_points", request)
    demo.require("a trajectory is planned", lambda: demo.trajectory, 30)
    demo.require("autonomous mode is available", lambda: demo.mode.is_autonomous_mode_available, 60)
    demo.call(ChangeOperationMode, "/api/operation_mode/change_to_autonomous", ChangeOperationMode.Request())

    began = time.time()
    next_report, top, driven, last = 0, 0.0, 0.0, demo.position
    result = "not arrived"
    while time.time() - began < TIMEOUT:
        if demo.wait(lambda: demo.arrived, 0.2):
            result = "ARRIVED"
            break
        now = time.time() - began
        driven += distance(demo.position, last)
        last = demo.position
        top = max(top, demo.speed)
        if now >= next_report:
            next_report = now + 3
            lights = sorted({COLORS.get(e.color, "?") for g in
                             (seen["lights"].traffic_light_groups if "lights" in seen else [])
                             for e in g.elements})
            print(f"t={now:5.1f}s  speed={demo.speed * 3.6:5.1f} km/h  driven={driven:6.1f} m  "
                  f"to goal={distance(demo.position, goal.position):6.1f} m  "
                  f"objects={len(seen['objects'].objects) if 'objects' in seen else 0:2d}  "
                  f"lights={','.join(lights) or '-'}", flush=True)
    print(f"driven: {driven:.0f} m, top speed: {top * 3.6:.1f} km/h")
    print(f"DRIVE_RESULT={result}")
    sys.exit(0 if result == "ARRIVED" else 1)


main()
