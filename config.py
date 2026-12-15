from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KNOWN_FACES_DIR = BASE_DIR / "known_faces"
UNKNOWN_LOGS_DIR = BASE_DIR / "unknown_logs"
DB_PATH = BASE_DIR / "detections.db"

CAMERA_INDEX = 0
YOLO_MODEL = "yolo11n.pt"      # downloads automatically on first run
PERSON_CONF = 0.5              # YOLO confidence for "person"
MATCH_THRESHOLD = 0.45         # cosine similarity; higher = stricter
PROCESS_EVERY_N_FRAMES = 3     # run AI every Nth frame for speed
UNKNOWN_COOLDOWN_SEC = 30      # min seconds between unknown snapshots