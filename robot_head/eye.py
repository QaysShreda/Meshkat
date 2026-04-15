from adafruit_servokit import ServoKit
import time

kit = ServoKit(channels=16)

SERVO_CH = 2  # Port/Channel 3 on PCA9685 = S3

# SG90/9g typical range (adjust if needed)
kit.servo[SERVO_CH].set_pulse_width_range(500, 2400)

CENTER = 90
LEFT = 20
RIGHT = 160

STEP = 1
DELAY = 0.03   # increase for slower (0.04 / 0.05)

def move_slow(start, end, step=1, delay=0.03):
    if start < end:
        rng = range(start, end + 1, step)
    else:
        rng = range(start, end - 1, -step)

    for a in rng:
        kit.servo[SERVO_CH].angle = a
        time.sleep(delay)

# 1) Set 90 immediately
while True:
    kit.servo[SERVO_CH].angle = CENTER
    time.sleep(0.8)
    kit.servo[SERVO_CH].angle = 60
    time.sleep(0.8)
    kit.servo[SERVO_CH].angle = 90
    time.sleep(0.8)
    kit.servo[SERVO_CH].angle = 120
    time.sleep(0.8)
    kit.servo[SERVO_CH].angle = 90




print("Done.")
