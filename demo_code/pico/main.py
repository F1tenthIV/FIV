import math
import sys
import time

try:
    import select
except ImportError:
    import uselect as select


MAX_BENCH_SPEED_MPS = 0.25
MAX_BENCH_STEERING_RAD = 0.30
WATCHDOG_MS = 500
POLL_MS = 50


def parse_frame(line):
    fields = line.strip().split(',')
    if len(fields) != 4 or fields[0] != 'C':
        return None

    try:
        sequence = int(fields[1])
        speed = float(fields[2])
        steering = float(fields[3])
    except ValueError:
        return None

    if sequence < 0 or not math.isfinite(speed) or not math.isfinite(steering):
        return None
    if abs(speed) > MAX_BENCH_SPEED_MPS:
        return None
    if abs(steering) > MAX_BENCH_STEERING_RAD:
        return None
    return sequence, speed, steering


def main():
    poller = select.poll()
    poller.register(sys.stdin, select.POLLIN)
    last_valid_frame = time.ticks_ms()
    watchdog_reported = False

    while True:
        if poller.poll(POLL_MS):
            line = sys.stdin.readline()
            frame = parse_frame(line) if line else None
            if frame is None:
                sys.stdout.write('NACK,INVALID_FRAME\n')
                sys.stdout.flush()
                continue

            sequence, speed, steering = frame
            if speed != 0.0 or steering != 0.0:
                sys.stdout.write('ACK,{},DISARMED\n'.format(sequence))
                sys.stdout.flush()
                continue

            last_valid_frame = time.ticks_ms()
            watchdog_reported = False
            sys.stdout.write('ACK,{},NEUTRAL\n'.format(sequence))
            sys.stdout.flush()

        if (
            not watchdog_reported
            and time.ticks_diff(time.ticks_ms(), last_valid_frame) > WATCHDOG_MS
        ):
            sys.stdout.write('WATCHDOG,STOP\n')
            sys.stdout.flush()
            watchdog_reported = True


if __name__ == '__main__':
    main()
