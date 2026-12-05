from fiv_teleop.keyboard_controls import (
    STOP,
    DriveCommand,
    command_for_key,
)


def test_wasd_sets_speed_and_steering_independently():
    command = command_for_key('w', 0.5, 0.3, STOP)
    command = command_for_key('a', 0.5, 0.3, command)

    assert command == DriveCommand(speed=0.5, steering_angle=0.3)


def test_s_reverses_and_d_steers_right():
    command = command_for_key('s', 0.5, 0.3, STOP)
    command = command_for_key('d', 0.5, 0.3, command)

    assert command == DriveCommand(speed=-0.5, steering_angle=-0.3)


def test_x_centers_and_space_stops():
    command = DriveCommand(speed=0.5, steering_angle=0.3)

    assert command_for_key('x', 0.5, 0.3, command) == DriveCommand(0.5, 0.0)
    assert command_for_key(' ', 0.5, 0.3, command) == STOP


def test_unrecognized_key_leaves_command_unchanged():
    command = DriveCommand(speed=0.5, steering_angle=0.3)

    assert command_for_key('z', 0.5, 0.3, command) == command
