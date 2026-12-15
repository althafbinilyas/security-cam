# Smart Security Camera

A simple webcam-based security camera that detects people, recognizes known faces, and logs unknown visitors.

## How It Works

The app runs a two-stage AI pipeline on your webcam feed:

1. **Human Detection (YOLO11n):** Scans the frame for people (`person` class).
2. **Face Recognition (InsightFace):** Crops each detected person and checks if their face matches anyone in `known_faces/`:
   - **Known person:** Draws a green box with their name.
   - **Unknown person:** Draws a red box, saves a snapshot to `unknown_logs/`, and logs the event (timestamp, `"Unknown"`, and snapshot path) in `detections.db` (SQLite), with a 30-second cooldown between alerts.
   - **No face visible:** Draws a yellow box labeled `"Person (no face visible)"`.

## Tools Used

- **OpenCV (`opencv-python`)** — webcam capture, drawing boxes/labels, and saving snapshots
- **Ultralytics (`ultralytics`)** — YOLO11n model for human detection
- **InsightFace (`insightface`) + ONNX Runtime (`onnxruntime`)** — `buffalo_l` face detection and embedding matching
- **NumPy (`numpy`)** — cosine similarity matching for face embeddings
- **SQLite (`sqlite3`)** — built-in Python database for logging unknown detections

## Folder Structure

```text
security_cam/
├── known_faces/        # Reference photos of known people
├── unknown_logs/       # Saved snapshots of unknown people
├── config.py           # Camera, model, threshold, and path settings
├── database.py         # SQLite setup and logging helpers
├── detector.py         # YOLO11n human detector
├── recognizer.py       # InsightFace face recognizer
├── main.py             # Main webcam loop
├── view_logs.py        # CLI viewer for detections.db
└── requirements.txt    # Python dependencies
```

## Installation

1. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

2. Activate the virtual environment:

   - **Windows (PowerShell):**
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     ```

3. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

## Adding Known Faces

Place `.jpg`, `.jpeg`, or `.png` photos inside `known_faces/` using either layout:

- **Single photo per person:** Name the file after the person:
  ```text
  known_faces/alice.jpg
  known_faces/bob.png
  ```
- **Multiple photos per person:** Put photos inside a folder named after the person:
  ```text
  known_faces/alice/1.jpg
  known_faces/alice/2.jpg
  ```

## Running the App

Start the security camera:

```bash
python main.py
```

Press **`q`** in the video window to quit.

> **Note:** On the first run, YOLO11n (`yolo11n.pt`) and InsightFace (`buffalo_l`) weights will download automatically.

To view logged unknown detections from `detections.db`:

```bash
python view_logs.py
```
