import math
import os
import select
import sys
import termios
import time
import tty

import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from rclpy.node import Node

from fiv_teleop.keyboard_controls import STOP, command_for_key, slew_command


class WasdTeleop(Node):
    def __init__(self):
        super().__init__('fiv_wasd_teleop')
        self.declare_parameter('command_topic', '/manual/drive')
        self.declare_parameter('max_speed', 1.5)
        self.declare_parameter('max_steering_angle', 0.30)
        self.declare_parameter('max_acceleration', 1.5)
        self.declare_parameter('max_deceleration', 1.5)
        self.declare_parameter('max_steering_rate', 1.2)
        self.declare_parameter('publish_rate', 50.0)

        self._max_speed = float(self.get_parameter('max_speed').value)
        self._max_steering_angle = float(
            self.get_parameter('max_steering_angle').value
        )
        self._max_acceleration = float(
            self.get_parameter('max_acceleration').value
        )
        self._max_deceleration = float(
            self.get_parameter('max_deceleration').value
        )
        self._max_steering_rate = float(
            self.get_parameter('max_steering_rate').value
        )
        publish_rate = float(self.get_parameter('publish_rate').value)
        limits = (
            self._max_speed,
            self._max_steering_angle,
            self._max_acceleration,
            self._max_deceleration,
            self._max_steering_rate,
            publish_rate,
        )
        if not all(math.isfinite(value) and value > 0.0 for value in limits):
            raise ValueError('Teleop limits and publish_rate must be positive and finite')

        self._publish_period = 1.0 / publish_rate
        self._command = STOP
        self._target_command = STOP
        self._publisher = self.create_publisher(
            AckermannDriveStamped,
            str(self.get_parameter('command_topic').value),
            10,
        )

    def _publish_command(self):
        message = AckermannDriveStamped()
        message.header.stamp = self.get_clock().now().to_msg()
        message.drive.speed = self._command.speed
        message.drive.steering_angle = self._command.steering_angle
        self._publisher.publish(message)

    def run_keyboard(self):
        if not sys.stdin.isatty():
            raise RuntimeError('WASD teleop requires an interactive terminal')

        terminal_settings = termios.tcgetattr(sys.stdin)
        try:
            tty.setraw(sys.stdin.fileno())
            print(
                'WASD: W forward, S reverse, A/D steer, X center steering, '
                'Space stop, Q quit'
            )
            sys.stdout.flush()
            last_publish_time = time.monotonic()
            while rclpy.ok():
                readable, _, _ = select.select(
                    [sys.stdin.fileno()], [], [], self._publish_period
                )
                if readable:
                    key = os.read(sys.stdin.fileno(), 1).decode(
                        sys.stdin.encoding or 'utf-8',
                        errors='replace',
                    )
                    if key.lower() == 'q' or key == '\x03':
                        break
                    self._target_command = command_for_key(
                        key,
                        self._max_speed,
                        self._max_steering_angle,
                        self._target_command,
                    )
                now = time.monotonic()
                self._command = slew_command(
                    self._command,
                    self._target_command,
                    now - last_publish_time,
                    self._max_acceleration,
                    self._max_deceleration,
                    self._max_steering_rate,
                )
                self._publish_command()
                last_publish_time = now
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, terminal_settings)
            print()
            self._target_command = STOP
            self._command = STOP
            self._publish_command()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = WasdTeleop()
        node.run_keyboard()
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
