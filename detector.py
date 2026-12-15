from ultralytics import YOLO


class HumanDetector:
    def __init__(self, model_path, conf):
        self.model = YOLO(model_path)
        self.conf = conf

    def detect(self, frame):
        """Return a list of (x1, y1, x2, y2) boxes for people only."""
        result = self.model(frame, classes=[0], conf=self.conf, verbose=False)[0]
        return [tuple(map(int, b.xyxy[0].tolist())) for b in result.boxes]