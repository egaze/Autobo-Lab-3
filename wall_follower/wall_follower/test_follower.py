import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped

class DebugMotion(Node):

    def __init__(self):
        super().__init__('debug_motion')

        self.publisher = self.create_publisher(
            TwistStamped,
            '/diff_cont/cmd_vel',
            10
        )

        self.timer = self.create_timer(0.5, self.timer_callback)

        self.step = 0
        self.get_logger().info("Debug motion node started.")

    def timer_callback(self):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "base_link"

        # Step-based movement pattern
        if self.step < 6:
            # Move forward slowly
            msg.twist.linear.x = 0.1
            msg.twist.angular.z = 0.0
            self.get_logger().info("Moving forward")

        elif self.step < 10:
            # Small rotation
            msg.twist.linear.x = 0.0
            msg.twist.angular.z = 0.3
            self.get_logger().info("Rotating")

        else:
            # Reset cycle
            self.step = -1
            self.get_logger().info("Resetting motion cycle")

        self.publisher.publish(msg)
        self.step += 1


def main(args=None):
    rclpy.init(args=args)
    node = DebugMotion()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()