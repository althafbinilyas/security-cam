import time
import cv2

import config
from database import init_db, log_unknown
from detector import HumanDetector
from recognizer import FaceRecognizer

GREEN, RED, YELLOW = (0, 200, 0), (0, 0, 255), (0, 200, 255)


def draw(frame, box, label, color):
    x1, y1, x2, y2 = box
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    cv2.putText(frame, label, (x1, max(y1 - 8, 15)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)


def main():
    config.UNKNOWN_LOGS_DIR.mkdir(exist_ok=True)
    config.KNOWN_FACES_DIR.mkdir(exist_ok=True)
    conn = init_db(config.DB_PATH)
    detector = HumanDetector(config.YOLO_MODEL, config.PERSON_CONF)
    recognizer = FaceRecognizer(config.KNOWN_FACES_DIR, config.MATCH_THRESHOLD)

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam")

    results = []          # cached (box, label, color) between AI frames
    last_unknown_ts = 0
    frame_idx = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        raw = frame.copy()

        if frame_idx % config.PROCESS_EVERY_N_FRAMES == 0:
            results = []
            for box in detector.detect(frame):
                ident = recognizer.identify(frame, box)
                if ident is None:
                    results.append((box, "Person (no face visible)", YELLOW))
                elif ident[0] == "Unknown":
                    results.append((box, "Unknown", RED))
                else:
                    results.append((box, ident[0], GREEN))

            has_unknown = any(label == "Unknown" for _, label, _ in results)
            if has_unknown and time.time() - last_unknown_ts > config.UNKNOWN_COOLDOWN_SEC:
                last_unknown_ts = time.time()
                name = time.strftime("unknown_%Y%m%d_%H%M%S.jpg")
                path = config.UNKNOWN_LOGS_DIR / name
                cv2.imwrite(str(path), raw)
                log_unknown(conn, path)
                print(f"[ALERT] Unknown person logged: {path.name}")

        for box, label, color in results:
            draw(frame, box, label, color)

        cv2.imshow("Smart Security Camera (q to quit)", frame)
        frame_idx += 1
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    conn.close()


if __name__ == "__main__":
    main()