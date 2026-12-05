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
