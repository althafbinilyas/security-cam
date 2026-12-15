import cv2
import numpy as np
from insightface.app import FaceAnalysis


class FaceRecognizer:
    def __init__(self, known_dir, threshold):
        self.threshold = threshold
        self.app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
        self.app.prepare(ctx_id=-1, det_size=(640, 640))
        self.names, self.embeddings = self._load_known(known_dir)

    def _load_known(self, known_dir):
        names, embs = [], []
        for path in sorted(known_dir.rglob("*")):
            if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            # known_faces/alice.jpg -> "alice" ; known_faces/alice/1.jpg -> "alice"
            name = path.parent.name if path.parent != known_dir else path.stem
            img = cv2.imread(str(path))
            faces = self.app.get(img) if img is not None else []
            if not faces:
                print(f"[warn] no face found in {path.name}, skipping")
                continue
            face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
            names.append(name)
            embs.append(face.normed_embedding)
        print(f"[info] loaded {len(names)} known face photo(s)")
        return names, np.array(embs) if embs else np.empty((0, 512))

    def identify(self, frame, person_box):
        """Return (label, score) or None if no face is visible in the person box."""
        h, w = frame.shape[:2]
        x1, y1, x2, y2 = person_box
        crop = frame[max(y1, 0):min(y2, h), max(x1, 0):min(x2, w)]
        if crop.size == 0:
            return None
        faces = self.app.get(crop)
        if not faces:
            return None
        face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
        if len(self.embeddings) == 0:
            return "Unknown", 0.0
        sims = self.embeddings @ face.normed_embedding
        best = int(np.argmax(sims))
        if sims[best] >= self.threshold:
            return self.names[best], float(sims[best])
        return "Unknown", float(sims[best])