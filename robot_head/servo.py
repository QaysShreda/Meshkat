import pigpio
import time

class StandardServo:


    def __init__(self, gpio: int, min_us: int = 1000, max_us: int = 2000, center_us: int = 1500):
        """
        gpio: Raspberry Pi GPIO number in BCM mode (e.g., 18)
        min_us / max_us: pulse range you consider safe for your servo
        center_us: center pulse (usually ~1500�s)

        Tip:
          Start with 1000-2000 and adjust if your servo doesn't reach full travel.
        """
        self.gpio = gpio
        self.min_us = int(min_us)
        self.max_us = int(max_us)
        self.center_us = int(center_us)

        # Connect to pigpio daemon (pigpiod)
        self.pi = pigpio.pi()
        # if not self.pi.connected:
        #     raise RuntimeError("pigpiod is not running. Start it with: sudo systemctl start pigpiod")

        # Set the pin as output (pigpio handles waveform generation)
        self.pi.set_mode(self.gpio, pigpio.OUTPUT)

        # Move to center at start (safe neutral position)
        self.center()

    def write_pulse_us(self, us: int):
        """
        Directly set pulse width in microseconds.
        Useful for calibration and fine control.

        Many servos accept 500..2500, but to be safe we clamp to a broad range.
        """
        us = int(us)
        us = max(500, min(2500, us))  # broad safety clamp
        self.pi.set_servo_pulsewidth(self.gpio, us)

    def write_angle(self, angle: float):
        """
        Set target angle in degrees (0..180).
        We convert angle -> pulse width between min_us and max_us.
        """
        angle = max(0.0, min(180.0, float(angle)))

        # Linear mapping: 0deg->min_us, 180deg->max_us
        us = self.min_us + (self.max_us - self.min_us) * (angle / 180.0)
        self.write_pulse_us(int(us))

    def center(self):
        """Move to center position."""
        self.write_pulse_us(self.center_us)

    def off(self):
        """
        Stop sending pulses (servo signal off).
        - This can reduce buzzing and power usage.
        - BUT the servo may stop holding position and can be moved by external force.
        """
        self.pi.set_servo_pulsewidth(self.gpio, 0)

    def close(self):
        """
        Clean shutdown:
          - turn signal off
          - disconnect pigpio
        """
        self.off()
        self.pi.stop()



