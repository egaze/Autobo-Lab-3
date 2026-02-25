"""
File: pid_wall_follower.py
Project: Lab 3 : Locomotion & Sensing
File Created: Sunday, 22nd February 2026 1:54:02 PM
Author: #TODO: Add author name
Email: eyiram.gaze@ashesi.edu.gh
Version: 1.0.0
Brief: <<brief>>
-----
Last Modified: Sunday, 22nd February 2026 2:05:41 PM
Modified By: #TODO: Add author name
-----
Copyright ©2026 #TODO: Add author name
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped
import math
import sys
import select
import termios
import tty

class PIDWallFollower(Node):

    def __init__(self):
        super().__init__('wall_follower_pid')

        # Desired distance from wall (meters)
        self.setpoint = 0.3

        # PID gains
        self.kp = 1.5
        self.ki = 0.0
        self.kd = 0.3

        self.integral = 0.0
        self.previous_error = 0.0

        self.base_speed = 0.3

        self.last_time = self.get_clock().now()

        self.scan_sub = self.create_subscription(LaserScan,'/scan', self.scan_callback, 10)

        self.cmd_pub = self.create_publisher(TwistStamped, '/diff_cont/cmd_vel', 10)

        self.running = True  # Start with False, wait for 's' key

        # Keyboard setup for 's' key
        # self.settings = termios.tcgetattr(sys.stdin)
        
        # Print instructions
        self.get_logger().info('PID WALL FOLLOWER STARTED')
        self.get_logger().info('*********************************')
        self.get_logger().info('Press "s" to START following wall')
        self.get_logger().info('Press "x" to STOP')
        self.get_logger().info('Press "q" to QUIT')
        self.get_logger().info('=================================')
        
        # Timer to check keyboard input
        # self.create_timer(0.1, self.check_keyboard)

    def scan_callback(self, msg):

        if not self.running:
            return
            
        # Get right-side distance (-90 degrees)
        angle = -math.pi / 2

        index = int((angle - msg.angle_min) / msg.angle_increment)
        index = max(0, min(len(msg.ranges) - 1, index))

        measured_distance = msg.ranges[index]

        # Compute dt
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        if dt == 0:
            return

        # PID Calculations
        error = self.setpoint - measured_distance

        # Proportional
        P = self.kp * error

        # Integral
        self.integral += error * dt
        I = self.ki * self.integral

        # Derivative
        derivative = (error - self.previous_error) / dt
        D = self.kd * derivative

        correction = P + I + D

        self.previous_error = error

        #  Control Output 
        twist = TwistStamped()
        twist.header.stamp = self.get_clock().now().to_msg()
        twist.header.frame_id = "base_link"

        if math.isfinite(measured_distance):
            if error < -0.02:
                twist.twist.linear.x = self.base_speed
                twist.twist.angular.z = correction
                self.get_logger().info("Too close")
            
            elif error > 0.02:
                twist.twist.linear.x = self.base_speed
                twist.twist.angular.z = correction
                self.get_logger().info("Too far")

            else:
                twist.twist.linear.x = self.base_speed
                twist.twist.angular.z = 0.0
                self.get_logger().info("Moving forward")
        
        else:
            twist.twist.linear.x = 0.0
            twist.twist.angular.z = 0.6
            self.get_logger().info("No wall detected, rotating")

        self.cmd_pub.publish(twist)

    def check_keyboard(self):
        if self.is_key_pressed():
            key = self.get_key()
            
            if key == 's':
                self.running = True
                self.get_logger().info(' STARTED ')
            elif key == 'x':
                self.running = False
                self.get_logger().info('  STOPPED ')
                # Stop the robot
                move = Twist()
                self.cmd_pub.publish(move)
            elif key == 'q':
                self.get_logger().info(' QUITTING ')
                # Stop robot before quitting
                move = Twist()
                self.cmd_pub.publish(move)
                rclpy.shutdown()
                sys.exit(0)
                
    def is_key_pressed(self):
        return select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], [])

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

def main(args=None):
    rclpy.init(args=args)
    node = PIDWallFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()