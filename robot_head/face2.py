import os
import cv2
from picamera2 import Picamera2

CASCADE_FILE = "haarcascade_frontalface_default.xml"

def main():
    if not os.path.exists(CASCADE_FILE):
        raise FileNotFoundError(f"Missing {CASCADE_FILE} in the same folder.")

    face_cascade = cv2.CascadeClassifier(CASCADE_FILE)
    if face_cascade.empty():
        raise RuntimeError("Failed to load cascade XML.")

    picam2 = Picamera2()
    config = picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"})
    picam2.configure(config)
    picam2.start()

    while True:
        frame = picam2.capture_array()  # RGB888

        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(60, 60)
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        cv2.imshow("Pi Camera Face Detection (ESC to exit)", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cv2.destroyAllWindows()
    picam2.stop()

if __name__ == "__main__":
    main()
