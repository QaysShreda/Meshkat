import cv2
from picamera2 import Picamera2

def main():
    picam2 = Picamera2()

    # Safe preview config
    config = picam2.create_preview_configuration(main={"size": (640, 480), "format": "RGB888"})
    picam2.configure(config)
    picam2.start()

    while True:
        frame = picam2.capture_array()   # RGB image
        # frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        cv2.imshow("Pi Camera (ESC to exit)", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cv2.destroyAllWindows()
    picam2.stop()

if __name__ == "__main__":
    main()
