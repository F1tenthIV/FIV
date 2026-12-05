# Bounded manual drive commands

`fiv_teleop` provides a small safety gate for manual Ackermann messages. It
subscribes to `/manual/drive`, clamps speed to 0.25 m/s and steering to
±0.30 rad by default, disables reverse, and publishes to `/drive`. If manual
commands stop for 0.5 seconds, it repeatedly publishes zero-speed commands
until fresh input arrives. These software limits are not a physical emergency
stop and do not replace the VESC's verified current/voltage limits.

## WASD keyboard control

Run the keyboard node in an interactive terminal after starting the guard:

```bash
ros2 run fiv_teleop wasd_teleop
```

`W` selects forward, `S` reverse, `A`/`D` select full left/right steering,
`X` centers steering, Space stops, and `Q` quits. Commands persist until
changed. The keyboard speed limit defaults to 1.5 m/s. Speed ramps at
1.5 m/s², braking at 1.5 m/s², and steering at 1.2 rad/s by default to avoid
abrupt motion. The keyboard node publishes at 50 Hz to `/manual/drive`; the
guard publishes at 50 Hz to `/drive`. Quitting sends a stop, and the guard
stops on stale input. Configure keyboard limits with
`-p max_speed:=...`, `-p max_steering_angle:=...`, `-p max_acceleration:=...`,
`-p max_deceleration:=...`, and `-p max_steering_rate:=...`.

Reverse is disabled by default in the guard. Simulation may enable it using
`-p allow_reverse:=true`; do not enable reverse on physical hardware without
reviewing the vehicle's safety requirements.

## Run

Build the package, then start the drive guard:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 run fiv_teleop drive_guard
```

In another terminal, send a held-forward command:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 topic pub --rate 10 /manual/drive \
  ackermann_msgs/msg/AckermannDriveStamped \
  "{drive: {speed: 0.10, steering_angle: 0.0}}"
```

Stop the publisher with Ctrl+C; the guard should publish zero speed after the
timeout. Change only the `speed` and `steering_angle` fields for low-speed
steering checks. Inspect `/drive` before attaching motor output.

Exactly one node should publish actuator commands on `/drive`. Stop the
autonomous controller before starting manual control. Begin with wheels raised,
the motor power disabled or limited, a physical emergency stop available, and
a spotter. Do not use this package on the physical chassis until the exact
VESC/servo gateway and power limits are verified.
