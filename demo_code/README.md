# Demo code: Jetson-to-Pico bench link

This folder is a non-actuating prototype for testing ROS 2 `/drive` command
transport from the Jetson Orin Nano to a Raspberry Pi Pico over USB serial.
It does not generate ESC or steering-servo signals and cannot drive the car.

The ESC was reported as a Traxxas Velineon KA1746. Confirm the exact model and
revision against its label and official manual before selecting an actuator
driver. This demo makes no assumptions about its signal calibration or BEC.

## Safety gate

- Keep the ESC disconnected from the motor and vehicle battery during this
  bench-link test. Power the Pico over USB only.
- Do not connect ESC/BEC power to the Pico or Jetson.
- The Pico firmware below has no GPIO/ PWM output code. It rejects any
  non-zero speed or steering command and only acknowledges neutral frames.
- This serial watchdog is not an emergency stop and does not stop a motor.
- Before motor testing, verify the ESC, steering-servo, battery discharge
  rating, power wiring, physical E-stop, and calibration with the team.

## Protocol

The Jetson sends newline-terminated ASCII frames:

```text
C,<sequence>,<speed_mps>,<steering_rad>
```

The Pico accepts only finite values within the configured *bench* bounds and
only when both motion fields are zero. Valid frames refresh a 500 ms serial
watchdog. The Pico replies with `ACK,<sequence>,<status>`. A timeout reports
`WATCHDOG,STOP`; it is status reporting only, because this prototype has no
actuator output.

## Pico setup

1. Install MicroPython for the exact Pico board using the Raspberry Pi
   instructions.
2. Copy `pico/main.py` onto the Pico as `main.py`.
3. Connect the Pico to the Jetson over USB. Do not connect the ESC.
4. Find the Pico serial device on the Jetson (commonly `/dev/ttyACM0`, but
   verify it rather than assuming).

## Jetson ROS 2 setup

In the sourced ROS 2 Humble environment, install pyserial if it is not already
available:

```bash
python3 -m pip install pyserial
```

Run the bench bridge with the verified serial device:

```bash
python3 demo_code/jetson/bench_serial_bridge.py --ros-args \
  -p serial_port:=/dev/ttyACM0
```

Publish only neutral commands while checking the serial link:

```bash
ros2 topic pub --rate 10 /drive ackermann_msgs/msg/AckermannDriveStamped \
  "{drive: {speed: 0.0, steering_angle: 0.0}}"
```

Check the bridge logs for Pico acknowledgements. Stop the publisher and verify
that the bridge reports a stale command and transmits neutral frames. Separately
unplug the USB cable and verify that the bridge reports the serial failure.
Neither test demonstrates ESC braking or physical motor-stop behavior.

## Not implemented

This demo intentionally does not calibrate or command the ESC or steering
servo, select a VESC/Traxxas driver, map m/s to throttle, or support autonomous
driving. Those require verified hardware documentation and a reviewed test
plan; do not enable motor output by adding guessed pulse widths.
