from adafruit_servokit import ServoKit
import time

kit = ServoKit(channels=16)

SERVO1 = 0  # channel 0
SERVO2 = 1  # channel 1

# Tune pulses if needed
kit.servo[SERVO1].set_pulse_width_range(500, 2500)
kit.servo[SERVO2].set_pulse_width_range(500, 2500)

while True:
    # Move both servos together
    for angle in (0, 45, 90, 135, 180):
        kit.servo[SERVO1].angle = angle
        kit.servo[SERVO2].angle = 180 - angle
        print("S1:", angle, " S2:", 180 - angle)
        time.sleep(5)
