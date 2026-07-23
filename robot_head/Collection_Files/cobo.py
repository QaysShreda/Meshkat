import time
from pathlib import Path

import cv2
import numpy as np
from picamera2 import Picamera2
from adafruit_servokit import ServoKit


# =========================
# Config
# =========================
FRAME_W, FRAME_H = 640, 480

SCALE_FACTOR = 1.2
MIN_NEIGHBORS = 5
MIN_SIZE = (60, 60)
PAD_RATIO = 0.10

# Servo
SERVO_CH = 0
PULSE_MIN = 500
PULSE_MAX = 2500

SERVO_CENTER = 90
SERVO_MIN = 20
SERVO_MAX = 160

# Centering (pan)
DEADZONE_PX = 15          # أصغر = دقة أعلى، أكبر = ثبات أكثر
GAIN = 0.01              # حساسيتك (ابدأ 0.05)
MAX_STEP_DEG = 2.5       # نعومة الحركة
SERVO_UPDATE_HZ = 25

# No face => slowly go to center
CENTER_RETURN_HZ = 15
CENTER_MAX_STEP_DEG = 1.5

# Age/Gender throttle
AGE_GENDER_EVERY = 0.8

# Eye-center approximation (inside face box)
EYE_Y_RATIO = 0.38       # 0.35–0.42 عادة ممتاز


# =========================
# Paths (models folder)
# =========================
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

AGE_PROTO = str(MODELS_DIR / "deploy_age.prototxt")
AGE_MODEL = str(MODELS_DIR / "age_net.caffemodel")
GENDER_PROTO = str(MODELS_DIR / "deploy_gender.prototxt")
GENDER_MODEL = str(MODELS_DIR / "gender_net.caffemodel")
FACE_CASCADE_PATH = str(MODELS_DIR / "haarcascade_frontalface_alt.xml")


# =========================
# Load models
# =========================
face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
if face_cascade.empty():
    raise RuntimeError(f"Failed to load cascade: {FACE_CASCADE_PATH}")

age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)
gender_net = cv2.dnn.readNetFromCaffe(GENDER_PROTO, GENDER_MODEL)

AGE_BUCKETS = ['(0-2)','(4-6)','(8-12)','(15-20)','(25-32)','(38-43)','(48-53)','(60-100)']
GENDER_LIST = ['Male','Female']
MODEL_MEAN_VALUES = (78.4263377603, 87.7689143744, 114.895847746)


def predict_age_gender(face_bgr: np.ndarray):
    blob = cv2.dnn.blobFromImage(
        face_bgr, 1.0, (227, 227),
        MODEL_MEAN_VALUES, swapRB=False
    )
    gender_net.setInput(blob)
    gender = GENDER_LIST[int(gender_net.forward()[0].argmax())]

    age_net.setInput(blob)
    age = AGE_BUCKETS[int(age_net.forward()[0].argmax())]
    return gender, age


# =========================
# Servo setup
# =========================
kit = ServoKit(channels=16)
kit.servo[SERVO_CH].set_pulse_width_range(PULSE_MIN, PULSE_MAX)

current_angle = float(SERVO_CENTER)
kit.servo[SERVO_CH].angle = current_angle
time.sleep(0.4)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def move_servo_towards(target_angle: float, max_step: float):
    global current_angle
    target_angle = clamp(target_angle, SERVO_MIN, SERVO_MAX)

    diff = target_angle - current_angle
    if abs(diff) < 0.01:
        return

    step = clamp(diff, -max_step, max_step)
    current_angle = clamp(current_angle + step, SERVO_MIN, SERVO_MAX)
    kit.servo[SERVO_CH].angle = current_angle


# =========================
# Face helpers
# =========================
def biggest_face(faces):
    if len(faces) == 0:
        return None
    return max(faces, key=lambda f: f[2] * f[3])


def expand_box(x, y, w, h, img_w, img_h, pad_ratio=0.10):
    pad = int(pad_ratio * w)
    x1 = max(0, x - pad)
    y1 = max(0, y - pad)
    x2 = min(img_w, x + w + pad)
    y2 = min(img_h, y + h + pad)
    return x1, y1, x2, y2


# =========================
# Camera
# =========================
picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"size": (FRAME_W, FRAME_H), "format": "RGB888"}))
picam2.start()
time.sleep(0.5)

img_cx = FRAME_W // 2
img_cy = FRAME_H // 2

last_servo_update = 0.0
servo_period = 1.0 / SERVO_UPDATE_HZ

last_center_update = 0.0
center_period = 1.0 / CENTER_RETURN_HZ

last_age_gender_time = 0.0
last_label = "..."

try:
    while True:
        now = time.time()
        frame_rgb = picam2.capture_array()
        frame_bgr = picam2.capture_array()

        gray = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=SCALE_FACTOR, minNeighbors=MIN_NEIGHBORS, minSize=MIN_SIZE
        )

        bf = biggest_face(faces)

        if bf is not None:
            x, y, w, h = bf
            x1, y1, x2, y2 = expand_box(x, y, w, h, FRAME_W, FRAME_H, PAD_RATIO)

            # ---- "Eye center" approximation داخل face box ----
            eye_cx = int(x + w * 0.50)
            eye_cy = int(y + h * EYE_Y_RATIO)

            dx = eye_cx - img_cx
            dy = eye_cy - img_cy  # (للعرض فقط، ما عندنا tilt حالياً)

            # ---- Servo Pan update (make dx -> 0) ----
            if (now - last_servo_update) >= servo_period:
                last_servo_update = now

                if abs(dx) > DEADZONE_PX:
                    # If servo direction is reversed, change + to -
                    target = current_angle + (dx * GAIN)
                    move_servo_towards(target, max_step=MAX_STEP_DEG)

            # ---- Age/Gender throttle ----
            if (now - last_age_gender_time) >= AGE_GENDER_EVERY:
                last_age_gender_time = now

                face_crop_rgb = frame_rgb[y1:y2, x1:x2]
                if face_crop_rgb.size != 0:
                    face_crop_bgr = cv2.cvtColor(face_crop_rgb, cv2.COLOR_RGB2BGR)
                    gender, age = predict_age_gender(face_crop_bgr)
                    last_label = f"{gender}, {age}"

            # ---- Draw ----
            cv2.rectangle(frame_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # centers
            cv2.circle(frame_bgr, (img_cx, img_cy), 5, (255, 0, 0), -1)   # image center
            cv2.circle(frame_bgr, (eye_cx, eye_cy), 5, (0, 255, 0), -1)   # target (eyes)

            cv2.putText(frame_bgr, last_label, (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            cv2.putText(frame_bgr, f"dx={dx} dy={dy} angle={current_angle:.1f}", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        else:
            # No face => return to 90 smoothly
            if (now - last_center_update) >= center_period:
                last_center_update = now
                move_servo_towards(SERVO_CENTER, max_step=CENTER_MAX_STEP_DEG)

            cv2.putText(frame_bgr, "No face -> center 90", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame_bgr, f"angle={current_angle:.1f}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        cv2.imshow("Robot Head: Eye-Center Tracking + Age/Gender", frame_bgr)
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    cv2.destroyAllWindows()
    picam2.stop()
