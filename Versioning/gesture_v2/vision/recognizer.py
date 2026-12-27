import time
from pathlib import Path
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL = Path(__file__).resolve().parents[1] / "models" / "gesture_recognizer.task"

class Recognizer:
    def __init__(self, hands=2):
        if not MODEL.exists():
            raise SystemExit(f"Model not found: {MODEL} (see README)")
        self.model = vision.GestureRecognizer.create_from_options(vision.GestureRecognizerOptions(
            base_options=python.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
            running_mode=vision.RunningMode.VIDEO, num_hands=hands))
        self.start, self.last = time.monotonic(), -1

    def read(self, frame):
        """Returns [(label, score, [(x, y), ...]), ...], one per hand."""
        h, w = frame.shape[:2]
        if w > 640:   # smaller copy for the model; points still map to the full frame
            frame = cv2.resize(frame, (640, h * 640 // w))
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        self.last = max(int((time.monotonic() - self.start) * 1000), self.last + 1)
        r = self.model.recognize_for_video(image, self.last)
        return [(g[0].category_name, g[0].score, [(p.x * w, p.y * h) for p in pts])
                for g, pts in zip(r.gestures, r.hand_landmarks)]

    def close(self):
        self.model.close()
