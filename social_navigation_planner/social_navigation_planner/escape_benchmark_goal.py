"""Publish a selected benchmark goal once on the Gazebo clock."""

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rosgraph_msgs.msg import Clock

from .escape_methods import BENCHMARK_GOAL_TIME, BENCHMARK_WORLD_GOALS


class BenchmarkGoal(Node):
    def __init__(self):
        super().__init__('escape_benchmark_goal')
        self.preset = self.declare_parameter('auto_goal_preset', 'goal').value
        world = self.declare_parameter('benchmark_world', 'dynamic').value
        goals = BENCHMARK_WORLD_GOALS.get(world, {})
        if self.preset not in goals:
            raise ValueError(f'Unknown auto goal: {world}/{self.preset}')
        self.x, self.y = goals[self.preset]
        self.sent = False
        self.publisher = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.create_subscription(Clock, '/clock', self.on_clock, qos_profile_sensor_data)

    def on_clock(self, msg):
        start = BENCHMARK_GOAL_TIME
        seconds = msg.clock.sec + msg.clock.nanosec * 1e-9
        if self.sent or seconds < start:
            return
        if seconds >= start + .5:
            self.sent = True
            self.get_logger().error('Benchmark goal missed its simulation-time window. Publish it manually or restart this run.')
            return
        if not self.publisher.get_subscription_count():
            return
        goal = PoseStamped()
        goal.header.frame_id = 'map'
        goal.header.stamp = msg.clock
        goal.pose.position.x = self.x
        goal.pose.position.y = self.y
        goal.pose.orientation.w = 1.
        self.publisher.publish(goal)
        self.sent = True
        self.get_logger().info(
            f'Benchmark goal {self.preset} ({self.x}, {self.y}) published at t={seconds:.3f}s')


def main(args=None):
    rclpy.init(args=args)
    node = BenchmarkGoal()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
