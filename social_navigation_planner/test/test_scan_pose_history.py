import math
import pytest
from social_navigation_planner.scan_pose_history import ScanPoseHistory
from social_navigation_planner.moving_obstacles import MotionTracks,scan_clusters


def test_capture_pose_interpolates_position_and_wrapped_yaw():
    history=ScanPoseHistory()
    history.add(0,1.,(0.,0.,math.pi-.1));history.add(0,1.2,(.2,.4,-math.pi+.1))
    p=history.at(0,1.1)
    assert p[:2]==pytest.approx((.1,.2))
    assert abs(abs(p[2])-math.pi)<1e-8


def test_missing_or_old_pose_is_not_replaced_with_current_pose():
    history=ScanPoseHistory()
    assert history.at(0,1.) is None
    history.add(0,1.,(0.,0.,0.));history.add(0,1.1,(.1,0.,0.))
    assert history.at(0,.9) is None
    assert history.at(0,1.2) is None
    assert history.at(0,1.12)[:2]==pytest.approx((.12,0.))
    assert not history.add(0,.5,(10.,10.,0.))
    assert history.at(0,1.1)[:2]==pytest.approx((.1,0.))
    history.clear();assert history.at(0,1.) is None


def test_rotating_robot_does_not_make_a_static_return_move_in_map():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from sensor_msgs.msg import LaserScan
    node=controller(2,empty_grid(),[1.])
    del node.pose_at_scan
    node.scan_pose_history=ScanPoseHistory()
    node.peer_poses=[(-3.,3.,0.),(-3.,-3.,0.),(0.,0.,.2)]
    for stamp,yaw in [(.8,0.),(1.,.2)]:
        for index,pose in enumerate(node.peer_poses):
            node.scan_pose_history.add(index,stamp,(0.,0.,yaw) if index==2 else pose)
    tracks=MotionTracks()
    for stamp in [.8,.9,1.]:
        scan=LaserScan();scan.header.stamp.nanosec=round((stamp-int(stamp))*1e9);scan.header.stamp.sec=int(stamp)
        scan.range_min=.08;scan.range_max=2.;scan.angle_min=-(stamp-.8);scan.ranges=[1.]
        points=node.scan_world_points(scan,2)
        assert points[0]==pytest.approx((1.,0.),abs=1e-7)
        tracks.observe(scan_clusters(points),stamp)
    assert tracks.recent(1.)[0].velocity==(0.,0.)


def test_unaligned_scan_does_not_refresh_local_freshness():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from sensor_msgs.msg import LaserScan
    node=controller(2,empty_grid(),[.4]);node.own_pose=(0.,0.,0.);node.peer_poses=[(-3.,3.,0.),(-3.,-3.,0.),node.own_pose]
    node.state_time=.4;node.last_scan_stamp=-math.inf
    del node.pose_at_scan;node.scan_pose_history=ScanPoseHistory()
    scan=LaserScan();scan.header.stamp.nanosec=400000000;scan.range_min=.08;scan.range_max=2.;scan.ranges=[1.]
    before=node.scan_wall;node.scan_callback(scan)
    assert node.last_scan_stamp==-math.inf and node.scan_wall==before


def test_scan_waits_for_capture_pose_then_retries_without_false_freshness():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from sensor_msgs.msg import LaserScan
    from geometry_msgs.msg import PoseArray,Pose
    node=controller(2,empty_grid(),[.4]);node.own_pose=(0.,0.,0.);node.peer_poses=[(-3.,3.,0.),(-3.,-3.,0.),node.own_pose]
    node.state_time=.4;node.last_scan_stamp=-math.inf
    del node.pose_at_scan;node.scan_pose_history=ScanPoseHistory()
    scan=LaserScan();scan.header.stamp.nanosec=400000000;scan.range_min=.08;scan.range_max=2.;scan.ranges=[1.]
    node.scan_callback(scan)
    assert node.last_scan_stamp==-math.inf
    msg=PoseArray();msg.header.frame_id='map';msg.header.stamp.nanosec=400000000
    for x,y,yaw in node.peer_poses:
        p=Pose();p.position.x=x;p.position.y=y;p.orientation.w=1.;msg.poses.append(p)
    node.team_state_callback(msg)
    assert node.last_scan_stamp==pytest.approx(.4)
    assert node.scan_points
    assert not node.pending_scans


def test_delayed_pose_does_not_starve_ten_hz_scan_captures():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from sensor_msgs.msg import LaserScan
    from geometry_msgs.msg import PoseArray,Pose
    node=controller(2,empty_grid(),[.4]);node.own_pose=(0.,0.,0.);node.peer_poses=[(-3.,3.,0.),(-3.,-3.,0.),node.own_pose]
    node.state_time=.4;node.last_scan_stamp=-math.inf
    del node.pose_at_scan;node.scan_pose_history=ScanPoseHistory()
    for i,p in enumerate(node.peer_poses):node.scan_pose_history.add(i,.1,p)
    for stamp in [.2,.3]:
        scan=LaserScan();scan.header.stamp.nanosec=round(stamp*1e9)
        scan.range_min=.08;scan.range_max=2.;scan.ranges=[1.]
        node.scan_callback(scan)
    assert len(node.pending_scans[2])==2
    msg=PoseArray();msg.header.frame_id='map';msg.header.stamp.nanosec=300000000
    for x,y,yaw in node.peer_poses:
        p=Pose();p.position.x=x;p.position.y=y;p.orientation.w=1.;msg.poses.append(p)
    node.team_state_callback(msg)
    assert node.last_scan_stamp==pytest.approx(.3)
    assert len(next(iter(node.lidar_motion.tracks.values())).history)==2
    assert not node.pending_scans


def test_team_publication_aligns_all_poses_to_one_capture_time():
    from test_mpc_formation_motion import coordinator, Capture
    from test_moving_obstacle_safety import empty_grid
    node=coordinator([(0.,0.,0.)]*3,empty_grid())
    node.pose_times=[1.10,1.08,1.12]
    node.scan_pose_history=ScanPoseHistory()
    node.team_state_pub=Capture()
    for index in range(3):
        for stamp in (.9,node.pose_times[index]):
            node.scan_pose_history.add(index,stamp,(index+stamp,.2*stamp,0.))
    node.publish_team_states()
    message=node.team_state_pub.messages[-1]
    assert message.header.stamp.sec+message.header.stamp.nanosec*1e-9==pytest.approx(1.08)
    for index,pose in enumerate(message.poses):
        assert (pose.position.x,pose.position.y)==pytest.approx((index+1.08,.216))
    node.publish_team_states()
    assert node.team_state_pub.messages[-1] is message


def test_localization_relay_publishes_without_waiting_for_planner_tick():
    from test_mpc_formation_motion import coordinator, Capture
    from test_moving_obstacle_safety import empty_grid
    node=coordinator([(0.,0.,0.)]*3,empty_grid())
    node.pose_times=[1.,1.,1.]
    node.pose_wall_times=[0.,0.,0.]
    node.trails=[[],[],[]]
    node.scan_pose_history=ScanPoseHistory()
    node.team_state_pub=Capture()
    for index in range(3):node.scan_pose_history.add(index,1.,(0.,0.,0.))
    for index in range(3):node.record_pose(index,.1,0.,0.,stamp=1.04)
    message=node.team_state_pub.messages[-1]
    assert message.header.stamp.sec+message.header.stamp.nanosec*1e-9==pytest.approx(1.04)
    assert len(message.poses)==3


def test_five_point_five_hz_scan_has_capture_pose_with_25_hz_localization():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from sensor_msgs.msg import LaserScan
    from geometry_msgs.msg import PoseArray,Pose
    clock=[0.]
    node=controller(2,empty_grid(),clock)
    del node.pose_at_scan
    node.scan_pose_history=ScanPoseHistory()
    node.last_scan_stamp=-math.inf
    node.peer_poses=[(-3.,3.,0.),(-3.,-3.,0.),(0.,0.,0.)]
    events=sorted([(index*.04,'pose') for index in range(31)]+
                  [(index/5.5,'scan') for index in range(1,7)])
    for stamp,kind in events:
        clock[0]=stamp
        if kind=='pose':
            message=PoseArray()
            message.header.frame_id='map'
            message.header.stamp.sec=int(stamp)
            message.header.stamp.nanosec=round((stamp-int(stamp))*1e9)
            for x,y,yaw in node.peer_poses:
                pose=Pose();pose.position.x=x;pose.position.y=y;pose.orientation.w=1.
                message.poses.append(pose)
            node.team_state_callback(message)
        else:
            scan=LaserScan()
            scan.header.stamp.sec=int(stamp)
            scan.header.stamp.nanosec=round((stamp-int(stamp))*1e9)
            scan.range_min=.08;scan.range_max=2.;scan.ranges=[.4]
            node.scan_callback(scan)
            assert node.last_scan_stamp==pytest.approx(stamp)


def test_duplicate_team_state_cannot_refresh_wall_freshness():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from geometry_msgs.msg import PoseArray,Pose
    node=controller(2,empty_grid(),[.4])
    message=PoseArray();message.header.frame_id='map';message.header.stamp.nanosec=400000000
    for _ in range(3):
        pose=Pose();pose.orientation.w=1.;message.poses.append(pose)
    node.team_state_callback(message)
    node.state_wall=123.
    node.team_state_callback(message)
    assert node.state_wall==123.


def test_fresh_pose_after_clock_reset_can_replace_previous_epoch_state():
    from test_mpc_formation_motion import controller
    from test_moving_obstacle_safety import empty_grid
    from geometry_msgs.msg import PoseArray,Pose
    node=controller(2,empty_grid(),[.1])
    node.state_time=10.
    node.last_team_state_capture=10.
    node.scan_pose_history=ScanPoseHistory()
    for index in range(3):node.scan_pose_history.add(index,10.,(10.,0.,0.))
    message=PoseArray();message.header.frame_id='map';message.header.stamp.nanosec=100000000
    for _ in range(3):
        pose=Pose();pose.orientation.w=1.;message.poses.append(pose)
    node.team_state_callback(message)
    assert node.state_time==pytest.approx(.1)
    assert node.scan_pose_history.at(0,.1)==pytest.approx((0.,0.,0.))
