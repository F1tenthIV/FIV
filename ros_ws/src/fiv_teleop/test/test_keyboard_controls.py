import pytest

from fiv_teleop.keyboard_controls import (
    STOP,
    DriveCommand,
    command_for_key,
    slew_command,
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


def test_slew_command_ramps_speed_and_steering():
    command = slew_command(
        STOP,
        DriveCommand(speed=0.25, steering_angle=0.30),
        0.1,
        max_acceleration=0.8,
        max_deceleration=1.5,
        max_steering_rate=1.2,
    )

    assert command.speed == pytest.approx(0.08)
    assert command.steering_angle == pytest.approx(0.12)


def test_slew_command_decelerates_before_reversing():
    command = slew_command(
        DriveCommand(speed=0.2, steering_angle=0.1),
        DriveCommand(speed=-0.2, steering_angle=-0.1),
        0.1,
        max_acceleration=0.8,
        max_deceleration=1.5,
        max_steering_rate=1.2,
    )

    assert command.speed == pytest.approx(0.05)
    assert command.steering_angle == pytest.approx(-0.02)


def test_slew_command_does_not_change_with_nonpositive_elapsed_time():
    command = DriveCommand(speed=0.2, steering_angle=0.1)

    assert slew_command(
        command,
        STOP,
        0.0,
        max_acceleration=0.8,
        max_deceleration=1.5,
        max_steering_rate=1.2,
    ) == command
