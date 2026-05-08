# face_detect.py — Face + mouth detection using OpenCV Haar Cascades
# No MediaPipe dependency — works on all Python versions
import cv2
import numpy as np
from src.utils.logger import get_logger

logger = get_logger("FaceDetect")

class FaceDetector:
    def __init__(self):
        # Built-in OpenCV cascades — no download needed
        self.face_cascade  = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.mouth_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_smile.xml"
        )
        if self.face_cascade.empty():
            raise RuntimeError("Face cascade failed to load.")
        logger.info("FaceDetector ready (OpenCV Haar Cascades).")

    def detect_face_and_mouth(self, frame: np.ndarray) -> dict:
        """
        Detect face and mouth ROI from BGR frame.
        Returns dict with face_box, mouth_box, mouth_roi, mar_approx.
        """
        gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray  = cv2.equalizeHist(gray)

        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80)
        )

        if len(faces) == 0:
            return {"detected": False}

        # Take the largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

        # Mouth region = bottom 40% of face
        mouth_y     = y + int(h * 0.60)
        mouth_h     = int(h * 0.40)
        face_roi    = gray[y:y+h, x:x+w]
        mouth_roi   = gray[mouth_y:mouth_y+mouth_h, x:x+w]
        mouth_color = frame[mouth_y:mouth_y+mouth_h, x:x+w]

        # Detect mouth open/close using pixel variance in mouth region
        mouth_var   = float(np.var(mouth_roi)) if mouth_roi.size > 0 else 0.0

        # Smile/open mouth detection in lower face
        mouths = self.mouth_cascade.detectMultiScale(
            mouth_roi,
            scaleFactor=1.7,
            minNeighbors=20,
            minSize=(25, 15)
        )

        mouth_open = len(mouths) > 0

        # Approximate MAR from variance (normalized 0-1)
        mar_approx = min(mouth_var / 800.0, 1.0)

        return {
            "detected"   : True,
            "face_box"   : (x, y, w, h),
            "mouth_open" : mouth_open,
            "mar_approx" : mar_approx,
            "mouth_roi"  : mouth_color,
            "mouth_var"  : mouth_var,
        }

    def draw_overlay(self, frame: np.ndarray, result: dict) -> np.ndarray:
        if not result.get("detected"):
            return frame
        x, y, w, h = result["face_box"]

        # Face box
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 128), 2)

        # Mouth region box
        mouth_y = y + int(h * 0.60)
        mouth_h = int(h * 0.40)
        color   = (0, 200, 255) if result["mouth_open"] else (100, 100, 200)
        cv2.rectangle(frame,
                      (x, mouth_y),
                      (x+w, mouth_y+mouth_h),
                      color, 2)
        return frame

    def release(self):
        pass   # nothing to release for Haar cascades