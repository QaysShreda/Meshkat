from adafruit_servokit import ServoKit
import time

kit = ServoKit(channels=16)

SERVO_CH = 0
kit.servo[SERVO_CH].set_pulse_width_range(500, 2500)

CENTER = 90
LEFT = 20
RIGHT = 160

STEP = 1
DELAY = 0.03
PAUSE = 0.25

def move_smooth(start, end, step=1, delay=0.03):
    if start < end:
        rng = range(start, end + 1, step)
    else:
        rng = range(start, end - 1, -step)

    for a in rng:
        kit.servo[SERVO_CH].angle = a
        time.sleep(delay)

# First time: set center immediately (NOT slowly)
kit.servo[SERVO_CH].angle = CENTER
time.sleep(0.8)

while True:
    # Center -> Left
    move_smooth(CENTER, LEFT, STEP, DELAY)
    time.sleep(PAUSE)

    # Left -> Center
    move_smooth(LEFT, CENTER, STEP, DELAY)
    time.sleep(PAUSE)

    # Center -> Right
    move_smooth(CENTER, RIGHT, STEP, DELAY)
    time.sleep(PAUSE)

    # Right -> Center
    move_smooth(RIGHT, CENTER, STEP, DELAY)
    time.sleep(PAUSE)
