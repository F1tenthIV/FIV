import math
import time

import rclpy
import serial
from ackermann_msgs.msg import AckermannDriveStamped
from rclpy.node import Node


class BenchSerialBridge(Node):
    def __init__(self):
        super().__init__('fiv_bench_serial_bridge')
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baud_rate', 115200)
        self.declare_parameter('drive_topic', '/drive')
        self.declare_parameter('command_timeout_sec', 0.5)
        self.declare_parameter('publish_rate', 20.0)
        self.declare_parameter('max_speed', 0.25)
        self.declare_parameter('max_steering_angle', 0.30)

        self._timeout = float(self.get_parameter('command_timeout_sec').value)
        self._rate = float(self.get_parameter('publish_rate').value)
        self._max_speed = float(self.get_parameter('max_speed').value)
        self._max_steering = float(
            self.get_parameter('max_steering_angle').value
        )
        limits = (self._timeout, self._rate, self._max_speed, self._max_steering)
        if not all(math.isfinite(value) and value > 0.0 for value in limits):
            raise ValueError('Bridge limits must be positive and finite')

        self._serial = serial.Serial(
            str(self.get_parameter('serial_port').value),
            int(self.get_parameter('baud_rate').value),
            timeout=0.0,
            write_timeout=0.1,
        )
        self._sequence = 0
        self._command = (0.0, 0.0)
        self._last_command_time = None
        self._last_serial_error_log = 0.0
        self._stale_reported = False
        self._rx_buffer = bytearray()
        self.create_subscription(
            AckermannDriveStamped,
            str(self.get_parameter('drive_topic').value),
            self._on_command,
            10,
        )
        self.create_timer(1.0 / self._rate, self._send_frame)
        self.get_logger().warning(
            'BENCH ONLY: Pico firmware rejects motion commands and has no '
            'ESC/servo outputs'
        )

    def _on_command(self, message):
        speed = float(message.drive.speed)
        steering = float(message.drive.steering_angle)
        if not math.isfinite(speed) or not math.isfinite(steering):
            self._command = (0.0, 0.0)
        else:
            speed = max(-self._max_speed, min(speed, self._max_speed))
            steering = max(-self._max_steering, min(steering, self._max_steering))
            self._command = (speed, steering)
        self._last_command_time = time.monotonic()
        self._stale_reported = False

    def _send_frame(self):
        command = self._command
        stale = (
            self._last_command_time is None
            or time.monotonic() - self._last_command_time > self._timeout
        )
        if stale:
            command = (0.0, 0.0)
            if not self._stale_reported:
                self.get_logger().warning(
                    'Drive command stale; sending neutral bench frame'
                )
                self._stale_reported = True

        self._sequence += 1
        frame = 'C,{},{:.6f},{:.6f}\n'.format(
            self._sequence,
            command[0],
            command[1],
        )
        try:
            self._serial.write(frame.encode('ascii'))
            incoming = self._serial.read(self._serial.in_waiting or 1)
            self._rx_buffer.extend(incoming)
            while b'\n' in self._rx_buffer:
                response, _, remainder = self._rx_buffer.partition(b'\n')
                self._rx_buffer = bytearray(remainder)
                self.get_logger().info(
                    'Pico: {}'.format(
                        response.decode('ascii', errors='replace').strip()
                    )
                )
        except (serial.SerialException, OSError) as error:
            now = time.monotonic()
            if now - self._last_serial_error_log >= 1.0:
                self.get_logger().error('Pico serial link failed: {}'.format(error))
                self._last_serial_error_log = now

    def destroy_node(self):
        try:
            self._serial.close()
        finally:
            super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = BenchSerialBridge()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
