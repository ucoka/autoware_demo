"""Drive about 100 m along a straight road of sample-map-planning."""

import math
import sys
import time

sys.path.insert(0, "/autoware_demo/common")
from awdemo import OBJECT_TYPES, Demo, make_pose  # noqa: E402

START = (3653.56, 73464.80, 18.95)
YAW = 1.697
GOAL_AT = 97.4  # [m] along the road from START

TIMEOUT = 120  # [s]

# sample_vehicle outline, measured from the rear axle [m]
FRONT, REAR, HALF_WIDTH = 3.79, 1.1, 0.95


def on_road(along, left=0.0):
    """Pose at a distance along the road and an offset to the left of the lane centre."""
    x = START[0] + along * math.cos(YAW) - left * math.sin(YAW)
    y = START[1] + along * math.sin(YAW) + left * math.cos(YAW)
    return make_pose(x, y, START[2] + 0.003 * along, YAW)


def road_position(p):
    dx, dy = p.x - START[0], p.y - START[1]
    return (dx * math.cos(YAW) + dy * math.sin(YAW),
            -dx * math.sin(YAW) + dy * math.cos(YAW))


def gap_to(obstacle, along, left):
    """Free space between the vehicle and the obstacle [m]; 0 means contact.

    Treats both as rectangles aligned with the road, so it is approximate while turning.
    """
    kind, obstacle_along, obstacle_left, _ = obstacle
    length, width, _ = OBJECT_TYPES[kind][2]
    ahead = max(obstacle_along - length / 2 - (along + FRONT),
                (along - REAR) - (obstacle_along + length / 2), 0)
    beside = max(abs(obstacle_left - left) - width / 2 - HALF_WIDTH, 0)
    return math.hypot(ahead, beside)


# scenario: (object type, metres along the road, metres left of centre, leaves once we stop)
# The lane is 3 m wide. The sample map does not link the opposite lane to this one, so
# Autoware can only avoid an obstacle within its own lane; otherwise it stops.
SCENARIOS = {
    "clear": None,
    "pedestrian": ("pedestrian", 60.0, 0.0, True),
    "parked-car": ("car", 55.0, 2.2, False),
    "blocking-car": ("car", 55.0, 1.4, True),
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "clear"
    if name not in SCENARIOS:
        sys.exit(f"Unknown scenario: {name}\nAvailable: {', '.join(SCENARIOS)}")
    obstacle = SCENARIOS[name]

    demo = Demo()
    demo.stop_and_clear()
    demo.place_vehicle(on_road(0))
    object_id = None
    if obstacle:
        kind, along, left, leaves = obstacle
        object_id = demo.add_object(kind, on_road(along, left))
        print(f"placed: {kind} {along:.0f} m ahead, {left:.1f} m left of centre", flush=True)
    demo.set_goal(on_road(GOAL_AT))
    demo.start_driving()

    began = time.time()
    stopped_since = None
    max_right = 0.0
    min_gap = math.inf
    parked_since = None
    result = "not arrived"
    next_report = 0.0
    while time.time() - began < TIMEOUT:
        if demo.wait(lambda: demo.arrived, 0.2):
            result = "ARRIVED"
            break
        now = time.time() - began
        along, left = road_position(demo.position)
        max_right = max(max_right, -left)
        if object_id:
            min_gap = min(min_gap, gap_to(obstacle, along, left))
        # The AI planner may stop too early for Autoware to report the arrival
        if abs(demo.speed) < 0.05 and abs(GOAL_AT - along) < 3:
            parked_since = parked_since or now
            if now - parked_since > 5:
                result = f"STOPPED {GOAL_AT - along:.1f} m before the goal"
                break
        else:
            parked_since = None
        if now >= next_report:
            next_report = now + 3
            print(f"t={now:5.1f}s  speed={demo.speed * 3.6:5.1f} km/h  "
                  f"along={along:5.1f} m  right of centre={-left:5.2f} m", flush=True)
        # Let the obstacle leave after the vehicle has waited for it for 5 s
        if object_id and leaves and along > 5 and abs(demo.speed) < 0.05:
            stopped_since = stopped_since or now
            if now - stopped_since > 5:
                print(f"STOPPED for the {kind}, which leaves now "
                      f"(rear axle to {kind} centre: {obstacle[1] - along:.1f} m)", flush=True)
                demo.remove_object(object_id)
                object_id = None
        else:
            stopped_since = None

    print(f"max shift to the right: {max_right:.2f} m")
    if obstacle:
        print(f"closest gap to the {obstacle[0]}: {min_gap:.2f} m"
              + ("  CONTACT" if min_gap <= 0 else ""))
    print(f"DRIVE_RESULT={result}")
    sys.exit(0 if result != "not arrived" and min_gap > 0 else 1)


main()
