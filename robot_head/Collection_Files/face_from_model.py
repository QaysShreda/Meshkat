import time
import cv2
import numpy as np
from picamera2 import Picamera2

# --------- Paths (edit if needed) ----------
FACE_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

AGE_PROTO = "models/deploy_age.prototxt"
AGE_MODEL = "models/age_net.caffemodel"
GENDER_PROTO = "models/deploy_gender.prototxt"
GENDER_MODEL = "models/gender_net.caffemodel"

# Age/Gender labels used by these models
AGE_BUCKETS = ['(0-2)', '(4-6)', '(8-12)', '(15-20)', '(25-32)', '(38-43)', '(48-53)', '(60-100)']
GENDER_LIST = ['Male', 'Female']

# Model mean values commonly used with these Caffe nets
MODEL_MEAN_VALUES = (78.4263377603, 87.7689143744, 114.895847746)

# --------- Load detectors ----------
face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)
gender_net = cv2.dnn.readNetFromCaffe(GENDER_PROTO, GENDER_MODEL)

# --------- Picamera2 setup ----------
picam2 = Picamera2()
# A balanced resolution for Pi 5
picam2.configure(picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"}))
picam2.start()
time.sleep(0.5)

def predict_age_gender(face_bgr: np.ndarray):
    # face_bgr: cropped face image
    blob = cv2.dnn.blobFromImage(
        face_bgr, 1.0, (227, 227),
        MODEL_MEAN_VALUES, swapRB=False
    )

    gender_net.setInput(blob)
    gender_preds = gender_net.forward()
    gender = GENDER_LIST[int(gender_preds[0].argmax())]

    age_net.setInput(blob)
    age_preds = age_net.forward()
    age = AGE_BUCKETS[int(age_preds[0].argmax())]

    return gender, age

while True:
    frame_rgb = picam2.capture_array()
    frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)

    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))

    for (x, y, w, h) in faces:
        # Expand a bit around the face
        pad = int(0.15 * w)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(frame_bgr.shape[1], x + w + pad)
        y2 = min(frame_bgr.shape[0], y + h + pad)

        face = frame_bgr[y1:y2, x1:x2]
        if face.size == 0:
            continue

        gender, age = predict_age_gender(face)

        label = f"{gender}, {age}"
        cv2.rectangle(frame_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame_bgr, label, (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("PiCam2 Age/Gender", frame_bgr)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cv2.destroyAllWindows()
picam2.stop()
