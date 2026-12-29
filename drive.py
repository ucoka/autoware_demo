import rclpy,math,time,sys
from rclpy.node import Node
from rclpy.qos import QoSProfile,DurabilityPolicy
from geometry_msgs.msg import Pose,PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
from autoware_adapi_v1_msgs.srv import InitializeLocalization,SetRoutePoints,ClearRoute,ChangeOperationMode
from autoware_adapi_v1_msgs.msg import RouteState,OperationModeState,LocalizationInitializationState
rclpy.init();n=Node('demo_drive');st={}
q=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL)
for T,t in((RouteState,'/api/routing/state'),(OperationModeState,'/api/operation_mode/state'),(LocalizationInitializationState,'/api/localization/initialization_state')):
    n.create_subscription(T,t,lambda m,t=t:st.__setitem__(t,m),q)
n.create_subscription(Odometry,'/localization/kinematic_state',lambda m:st.__setitem__('odom',m),1)
from autoware_planning_msgs.msg import Trajectory
for t in('/planning/trajectory','/planning/scenario_planning/trajectory'): n.create_subscription(Trajectory,t,lambda m:st.__setitem__('traj',m),1)
def gap(a,b): return math.hypot(a.x-b.x,a.y-b.y)
def at_start(): return gap(st['odom'].pose.pose.position,S.position)<1.0
def fresh_traj():
    t=st['traj'].points
    return min(gap(q.pose.position,st['odom'].pose.pose.position) for q in t)<2.0 and max(q.longitudinal_velocity_mps for q in t)>1.0
def settle(s): until(lambda:False,s)
def until(f,s):
    e=time.time()+s
    while time.time()<e:
        rclpy.spin_once(n,timeout_sec=.1)
        try:
            if f(): return True
        except KeyError: pass
    return False
def call(T,name,r):
    c=n.create_client(T,name)
    if not c.wait_for_service(10): sys.exit(name+': no service')
    f=c.call_async(r);rclpy.spin_until_future_complete(n,f,timeout_sec=15)
    s=f.result().status if f.result() else None
    print(name,'success=%s %s'%(s.success,s.message) if s else 'TIMEOUT',flush=True);return bool(s and s.success)
def pose(x,y,z,w):
    p=Pose();p.position.x,p.position.y,p.position.z=x,y,z;p.orientation.z,p.orientation.w=math.sin(w/2),math.cos(w/2);return p
S,G=pose(3653.56,73464.80,18.95,1.697),pose(3641.28,73561.38,19.25,1.697)
p=PoseWithCovarianceStamped();p.header.frame_id='map';p.header.stamp=n.get_clock().now().to_msg();p.pose.pose=S
p.pose.covariance[0]=p.pose.covariance[7]=.25;p.pose.covariance[35]=.07
if until(lambda:st['/api/routing/state'].state in(2,3),3):
    call(ChangeOperationMode,'/api/operation_mode/change_to_stop',ChangeOperationMode.Request())
    call(ClearRoute,'/api/routing/clear_route',ClearRoute.Request())
if not call(InitializeLocalization,'/api/localization/initialize',InitializeLocalization.Request(pose=[p])): sys.exit('DRIVE_RESULT=init failed')
print('localized:',until(lambda:st['/api/localization/initialization_state'].state==3 and 'odom' in st,15),flush=True)
moved=until(at_start,15);settle(2);print('vehicle at start:',moved,flush=True)
if not moved: sys.exit('DRIVE_RESULT=vehicle did not move to start')
print('route API ready:',until(lambda:st['/api/routing/state'].state==1,15),flush=True)
r=SetRoutePoints.Request();r.header.frame_id='map';r.header.stamp=n.get_clock().now().to_msg();r.goal=G
if not call(SetRoutePoints,'/api/routing/set_route_points',r): sys.exit('DRIVE_RESULT=route failed')
st.pop('traj',None);tr=until(fresh_traj,20);print('new trajectory from start:',tr,flush=True)
settle(2);ok=tr and until(lambda:st['/api/operation_mode/state'].is_autonomous_mode_available,15);print('autonomous available:',ok,flush=True)
if not ok or not call(ChangeOperationMode,'/api/operation_mode/change_to_autonomous',ChangeOperationMode.Request()): sys.exit('DRIVE_RESULT=engage failed')
t0=time.time();done=False
while not done and time.time()-t0<60:
    done=until(lambda:st['/api/routing/state'].state==3,3);o=st['odom'];c=o.pose.pose.position
    print('t=%4.1fs speed=%5.1f km/h distance to goal=%6.1f m'%(time.time()-t0,o.twist.twist.linear.x*3.6,math.hypot(c.x-G.position.x,c.y-G.position.y)),flush=True)
sys.exit(print('DRIVE_RESULT='+('ARRIVED' if done else 'not arrived')) or (0 if done else 1))
