from adafruit_servokit import ServoKit
import time
import random

kit = ServoKit(channels=16)

SERVO_CH = 1
kit.servo[SERVO_CH].set_pulse_width_range(500, 2500)

MIN_ANGLE = 30
MAX_ANGLE = 70

# Faster "talking" settings
STEP = 3                 # ???? = ???? (?? ??? ?????)
MOVE_DELAY = 0.006       # ???? = ????
PAUSE_MIN = 0.03         # ???? ???? ????
PAUSE_MAX = 0.12         # ???? ????

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def move_smooth(current, target, step=3, delay=0.006):
    target = clamp(target, MIN_ANGLE, MAX_ANGLE)
    if current < target:
        rng = range(current, target + 1, step)
    else:
        rng = range(current, target - 1, -step)

    last = current
    for a in rng:
        kit.servo[SERVO_CH].angle = a
        time.sleep(delay)
        last = a
    return last

# Start position
current = int((MIN_ANGLE + MAX_ANGLE) / 2)
kit.servo[SERVO_CH].angle = current
time.sleep(0.3)

while True:
    # Random "mouth open" target within limits
    # Bias toward middle angles to look natural
    target = int(random.triangular(MIN_ANGLE, MAX_ANGLE, (MIN_ANGLE + MAX_ANGLE) / 2))

    # Move quickly to target
    current = move_smooth(current, target, STEP, MOVE_DELAY)

    # Small random pause like human talking
    time.sleep(random.uniform(PAUSE_MIN, PAUSE_MAX))

    # Sometimes do a quick extra tick to mimic syllables
    if random.random() < 0.35:
        target2 = int(random.triangular(MIN_ANGLE, MAX_ANGLE, current))
        current = move_smooth(current, target2, STEP, MOVE_DELAY)
        time.sleep(random.uniform(0.02, 0.08))

