from dataclasses import dataclass


@dataclass(frozen=True)
class DriveCommand:
    speed: float
    steering_angle: float


STOP = DriveCommand(speed=0.0, steering_angle=0.0)


def command_for_key(key, speed_limit, steering_limit, command):
    """Apply one WASD key to the persistent manual command."""
    key = key.lower()
    if key == 'w':
        return DriveCommand(speed_limit, command.steering_angle)
    if key == 's':
        return DriveCommand(-speed_limit, command.steering_angle)
    if key == 'a':
        return DriveCommand(command.speed, steering_limit)
    if key == 'd':
        return DriveCommand(command.speed, -steering_limit)
    if key == 'x':
        return DriveCommand(command.speed, 0.0)
    if key == ' ':
        return STOP
    return command


def _move_towards(current, target, max_delta):
    if target > current:
        return min(target, current + max_delta)
    return max(target, current - max_delta)


def slew_command(
    command,
    target,
    elapsed_sec,
    max_acceleration,
    max_deceleration,
    max_steering_rate,
):
    if elapsed_sec <= 0.0:
        return command

    if command.speed * target.speed < 0.0:
        speed_target = 0.0
        speed_rate = max_deceleration
    elif abs(target.speed) > abs(command.speed):
        speed_target = target.speed
        speed_rate = max_acceleration
    else:
        speed_target = target.speed
        speed_rate = max_deceleration

    speed = _move_towards(
        command.speed,
        speed_target,
        speed_rate * elapsed_sec,
    )
    steering_angle = _move_towards(
        command.steering_angle,
        target.steering_angle,
        max_steering_rate * elapsed_sec,
    )
    return DriveCommand(speed, steering_angle)
