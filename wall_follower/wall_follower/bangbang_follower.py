#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import sys
import select
import termios
import tty


class LimoWallFollower(Node):

    def __init__(self):
        super().__init__('limo_wall_follower')

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10)

        self.desired_distance = 0.3
        self.safe_distance = 0.5
        self.running = False  # Start with False, wait for 's' key

        # Keyboard setup for 's' key
        self.settings = termios.tcgetattr(sys.stdin)
        
        # Print instructions
        self.get_logger().info('=================================')
        self.get_logger().info('BANG-BANG WALL FOLLOWER STARTED')
        self.get_logger().info('=================================')
        self.get_logger().info('Press "s" to START following wall')
        self.get_logger().info('Press "x" to STOP')
        self.get_logger().info('Press "q" to QUIT')
        self.get_logger().info('=================================')
        
        # Timer to check keyboard input
        self.create_timer(0.1, self.check_keyboard)

    def scan_callback(self, msg):

        if not self.running:
            return

        front = msg.ranges[len(msg.ranges)//2]
        right = msg.ranges[len(msg.ranges)//4]
        
        if front < 0.1 or front > 10:
            front = 3.0
        if right < 0.1 or right > 10:
            right = 3.0

        linear_speed = 0.2
        turn_speed = 0.0

        if front < self.safe_distance:
            turn_speed = 0.5
            self.get_logger().info('Obstacle ahead - turning left')
        elif right > self.desired_distance:
            turn_speed = -0.5
            self.get_logger().info('Too far - turning right')
        elif right < self.desired_distance:
            turn_speed = 0.5
            self.get_logger().info('Too close - turning left')
        else:
            turn_speed = 0.0
            self.get_logger().info('Perfect - going straight')

        move = Twist()
        move.linear.x = linear_speed
        move.angular.z = turn_speed

        self.publisher.publish(move)

    def check_keyboard(self):
        if self.is_key_pressed():
            key = self.get_key()
            
            if key == 's':
                self.running = True
                self.get_logger().info('>>> STARTED <<<')
            elif key == 'x':
                self.running = False
                self.get_logger().info('>>> STOPPED <<<')
                # Stop the robot
                move = Twist()
                self.publisher.publish(move)
            elif key == 'q':
                self.get_logger().info('>>> QUITTING <<<')
                # Stop robot before quitting
                move = Twist()
                self.publisher.publish(move)
                rclpy.shutdown()
                # sys.exit(0)

    def is_key_pressed(self):
        return select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], [])

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key


def main():
    rclpy.init()
    node = LimoWallFollower()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()