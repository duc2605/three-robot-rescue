"""Resume a paused Gazebo world on the first map goal from RViz."""

import math
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.clock import Clock, ClockType
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros_gz_interfaces.srv import ControlWorld


class SimulationGoalStart(Node):
    def __init__(self):
        super().__init__('simulation_goal_start')
        world = self.declare_parameter('world', 'social_corridor').value
        self.world_control = self.create_client(ControlWorld, f'/world/{world}/control')
        self.goal = None
        self.started = False
        self.request = None
        self.request_deadline = 0.0
        self.goal_publisher = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.create_subscription(PoseStamped, '/simulation_start_goal', self.on_goal, 10)
        self.timer = self.create_timer(0.2, self.try_start, clock=Clock(clock_type=ClockType.STEADY_TIME))
        self.get_logger().info('Gazebo is waiting for 2D Goal Pose in RViz.')

    def on_goal(self, message):
        position = message.pose.position
        if message.header.frame_id not in ('map', '') or not all(
                math.isfinite(value) for value in (position.x, position.y)):
            self.get_logger().warning('Choose a goal with finite coordinates in the map frame.')
            return
        if self.started:
            self.goal_publisher.publish(message)
            return
        self.goal = message
        self.try_start()

    def try_start(self):
        if self.goal is None:
            return
        if self.request is not None:
            if not self.request.done() and time.monotonic() >= self.request_deadline:
                self.world_control.remove_pending_request(self.request)
                self.request = None
                self.get_logger().warning('Gazebo world control timed out. Retrying.')
            return
        if not self.world_control.service_is_ready() or not self.goal_publisher.get_subscription_count():
            return
        command = ControlWorld.Request()
        command.world_control.pause = False
        self.request = self.world_control.call_async(command)
        self.request_deadline = time.monotonic() + 8.0
        self.request.add_done_callback(self.on_resume)

    def on_resume(self, request):
        if self.request is not request:
            return
        self.request = None
        try:
            response = request.result()
        except Exception as error:
            self.get_logger().warning(f'Gazebo world control failed: {error}')
            return
        if response is None or not response.success:
            self.get_logger().warning('Gazebo did not confirm resume. Retrying.', throttle_duration_sec=3.0)
            return
        self.started = True
        self.timer.cancel()
        self.goal_publisher.publish(self.goal)
        self.goal = None
        self.get_logger().info('Gazebo resumed and the selected goal was sent to navigation.')


def main(args=None):
    rclpy.init(args=args)
    node = SimulationGoalStart()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
