# vl53l1x_distance_only.py
# Install: pip3 install adafruit-circuitpython-vl53l1x

import time
import board
import busio
import adafruit_vl53l1x

i2c = busio.I2C(board.SCL, board.SDA)

# VL53L1X default address is usually 0x29
sensor = adafruit_vl53l1x.VL53L1X(i2c, address=0x29)

sensor.start_ranging()
time.sleep(0.05)

try:
    while True:
        d_mm = sensor.distance  # mm
        print(f"{d_mm} cm")
        time.sleep(0.1)
except KeyboardInterrupt:
    pass
finally:
    try:
        sensor.stop_ranging()
    except Exception:
        pass
