
import time
import gc
import RPi.GPIO as GPIO


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def ease_in_out_cubic(t: float) -> float:
    """Smooth easing 0..1 -> 0..1 (slow start/end)."""
    t = clamp(t, 0.0, 1.0)
    if t < 0.5:
        return 4 * t * t * t
    return 1 - pow(-2 * t + 2, 3) / 2


class Servo:
    def __init__(
        self,
        gpio_pin: int,
        freq_hz: int = 50,
        min_duty: float = 2.5,
        max_duty: float = 12.5,
        start_angle: float = 90.0,
        min_angle: float = 0.0,
        max_angle: float = 180.0,
    ):
        self.gpio = int(gpio_pin)
        self.freq = int(freq_hz)
        self.min_duty = float(min_duty)
        self.max_duty = float(max_duty)
        self.min_angle = float(min_angle)
        self.max_angle = float(max_angle)

        self.current_angle = clamp(float(start_angle), self.min_angle, self.max_angle)
        self._closed = False

        GPIO.setup(self.gpio, GPIO.OUT)
        self.pwm = GPIO.PWM(self.gpio, self.freq)
        self.pwm.start(0)

        # go to start angle
        self._apply_angle(self.current_angle)
        time.sleep(0.35)

    # ---------- core mapping ----------
    def _clamp_angle(self, angle: float) -> float:
        return clamp(float(angle), self.min_angle, self.max_angle)

    def angle_to_duty(self, angle: float) -> float:
        angle = self._clamp_angle(angle)
        return self.min_duty + (angle / 180.0) * (self.max_duty - self.min_duty)

    def _apply_angle(self, angle: float):
        self.pwm.ChangeDutyCycle(self.angle_to_duty(angle))

    # ---------- hold/release ----------
    def release(self):
        """Stop pulses (quiet)."""
        self.pwm.ChangeDutyCycle(0)

    def _pulse_hold_once(self, pulse_on: float = 0.06):
        """Short hold pulse then release (reduces jitter during wait)."""
        self._apply_angle(self.current_angle)
        time.sleep(pulse_on)
        self.release()

    # ---------- move modes ----------
    def move_normal(self, angle: float, settle: float = 0.25, hold: bool = True):
        """
        Normal (fast) move to absolute angle.
        hold=True keeps holding torque (can buzz a bit).
        hold=False releases after moving (quiet, but may drift).
        """
        if self._closed:
            return
        angle = self._clamp_angle(angle)
        self._apply_angle(angle)
        time.sleep(settle)
        self.current_angle = angle
        if not hold:
            self.release()

    
    def move_soft(self, angle: float, duration: float = 4.0, update_hz: int = 180, hold: bool = True):
        """
        Soft (slow + smooth) move to absolute angle using easing.
        duration bigger => slower.
        update_hz bigger => smoother (150..220 good).
        """
        if self._closed:
            return

        start = self.current_angle
        end = self._clamp_angle(angle)

        duration = max(0.10, float(duration))
        update_hz = max(50, int(update_hz))
        dt = 1.0 / update_hz

        t0 = time.perf_counter()
        while True:
            t = time.perf_counter() - t0
            if t >= duration:
                break

            r = t / duration
            e = ease_in_out_cubic(r)
            a = start + (end - start) * e
            self._apply_angle(a)
            time.sleep(dt)

        self._apply_angle(end)
        time.sleep(0.20)
        self.current_angle = end

        if not hold:
            self.release()

    def move_by(self, delta_deg: float, mode: str = "soft", **kwargs):
        """Relative move (+/- degrees). mode: 'normal' or 'soft'."""
        target = self.current_angle + float(delta_deg)
        if (mode or "").lower() == "normal":
            self.move_normal(target, **kwargs)
        else:
            self.move_soft(target, **kwargs)

    # ---------- waiting without jitter ----------
    def wait(self, seconds: float, mode: str = "pulse", pulse_every: float = 0.25, pulse_on: float = 0.06):
        """
        Wait between moves.
        mode:
          - 'hold'    : continuous PWM (stable but can buzz)
          - 'release' : silent, may drift
          - 'pulse'   : short pulse-hold (best balance)
        """
        if self._closed:
            return
        seconds = max(0.0, float(seconds))
        m = (mode or "pulse").lower()

        if seconds <= 0:
            return

        if m == "hold":
            self._apply_angle(self.current_angle)
            time.sleep(seconds)
            return

        if m == "release":
            self.release()
            time.sleep(seconds)
            return

        # pulse
        pulse_every = max(0.10, float(pulse_every))
        pulse_on = max(0.02, min(0.15, float(pulse_on)))

        end_t = time.perf_counter() + seconds
        while time.perf_counter() < end_t:
            self._pulse_hold_once(pulse_on=pulse_on)
            time.sleep(pulse_every)

    # ---------- cleanup ----------
    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            self.release()
        except Exception:
            pass
        try:
            self.pwm.stop()
        except Exception:
            pass
        self.pwm = None



def main():
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BCM)  # ? BCM

    # If head hits ends and jitters, limit range (example 20..160)
    servo = Servo(
        gpio_pin=18,
        min_duty=2.5,
        max_duty=12.5,
        start_angle=60,
        min_angle=60,
        max_angle=90,
    )

    try:
        # ---------- NORMAL (fast) ----------
        servo.move_normal(50, hold=True)
        servo.wait(.2, mode="pulse")   # quiet waiting (no jerky buzzing)

        servo.move_normal(80, hold=True)
        servo.wait(.2, mode="pulse") 

        servo.move_normal(50, hold=True)
        servo.wait(.2, mode="pulse")
        
        servo.move_normal(80, hold=True)
        servo.wait(.2, mode="pulse")  
          # quiet waiting (no jerky buzzing)
        servo.move_normal(60, hold=True)
        servo.wait(.2, mode="pulse")   # quiet waiting (no jerky buzzing)

        servo.move_normal(80, hold=True)
        servo.wait(.2, mode="pulse") 

        servo.move_normal(60, hold=True)
        servo.wait(.2, mode="pulse")
        
        servo.move_normal(80, hold=True)
        servo.wait(.2, mode="pulse")  




        # servo.move_normal(90, hold=True)
        # servo.wait(1.5, mode="pulse")

        # ---------- SOFT (slow + smooth) ----------
        # servo.move_soft(90, duration=4.0, update_hz=180, hold=True)
        # servo.wait(2.0, mode="pulse")

        # servo.move_soft(20, duration=5.5, update_hz=200, hold=True)
        # servo.wait(2.0, mode="pulse")

        # servo.move_soft(160, duration=6.5, update_hz=200, hold=True)
        # servo.wait(2.0, mode="pulse")

        # # ---------- RELATIVE (+/- degrees) ----------
        # servo.move_by(-30, mode="soft", duration=3.0, update_hz=200, hold=True)
        # servo.wait(1.0, mode="pulse")

        # servo.move_by(+60, mode="soft", duration=3.5, update_hz=200, hold=True)
        # servo.wait(1.0, mode="pulse")

    except KeyboardInterrupt:
        pass
    finally:
        servo.close()
        del servo
        gc.collect()
        GPIO.cleanup()


if __name__ == "__main__":
    main()