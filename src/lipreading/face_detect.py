# face_detect.py — Face and landmark detection using MediaPipe FaceMesh
import cv2
import mediapipe as mp
import numpy as np
from src.utils.logger import get_logger

logger = get_logger("FaceDetect")

# MediaPipe lip landmark indices (outer + inner ring)
OUTER_LIP = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409,
              291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
INNER_LIP = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415,
             308, 324, 318, 402, 317, 14, 87, 178, 88, 95]

# Key indices for MAR (Mouth Aspect Ratio)
# Vertical pairs: top-bottom
MAR_VERTICAL   = [(13, 14), (82, 87), (312, 317)]
# Horizontal: left-right corners
MAR_HORIZONTAL = (61, 291)


class FaceDetector:
    def __init__(self, max_faces: int = 1):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=max_faces,
            refine_landmarks=True,       # enables iris + detailed lips
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles
        logger.info("FaceDetector ready (MediaPipe FaceMesh).")

    def detect(self, frame: np.ndarray):
        """
        Run face mesh detection on a BGR frame.
        Returns MediaPipe results object.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.face_mesh.process(rgb)
        return results

    def get_landmarks(self, results, frame_shape: tuple) -> list[dict] | None:
        """
        Extract pixel-space landmarks from results.
        Returns list of dicts with 'x','y','z' per landmark, or None.
        """
        if not results.multi_face_landmarks:
            return None

        h, w = frame_shape[:2]
        landmarks = []
        for lm in results.multi_face_landmarks[0].landmark:
            landmarks.append({
                "x": int(lm.x * w),
                "y": int(lm.y * h),
                "z": lm.z
            })
        return landmarks

    def get_lip_points(self, landmarks: list[dict]) -> dict:
        """Extract outer and inner lip coordinates."""
        outer = np.array([[landmarks[i]["x"], landmarks[i]["y"]]
                          for i in OUTER_LIP], dtype=np.float32)
        inner = np.array([[landmarks[i]["x"], landmarks[i]["y"]]
                          for i in INNER_LIP], dtype=np.float32)
        return {"outer": outer, "inner": inner}

    def compute_mar(self, landmarks: list[dict]) -> float:
        """
        Compute Mouth Aspect Ratio (MAR).
        MAR = avg vertical distance / horizontal distance
        Higher MAR = more open mouth.
        """
        # Vertical distances
        v_dists = []
        for top_idx, bot_idx in MAR_VERTICAL:
            top = np.array([landmarks[top_idx]["x"], landmarks[top_idx]["y"]])
            bot = np.array([landmarks[bot_idx]["x"], landmarks[bot_idx]["y"]])
            v_dists.append(np.linalg.norm(top - bot))

        avg_vertical = np.mean(v_dists)

        # Horizontal distance
        left  = np.array([landmarks[MAR_HORIZONTAL[0]]["x"],
                           landmarks[MAR_HORIZONTAL[0]]["y"]])
        right = np.array([landmarks[MAR_HORIZONTAL[1]]["x"],
                           landmarks[MAR_HORIZONTAL[1]]["y"]])
        horizontal = np.linalg.norm(left - right) + 1e-6

        return float(avg_vertical / horizontal)

    def draw_lips(self, frame: np.ndarray, lip_points: dict) -> np.ndarray:
        """Draw lip contours on frame."""
        cv2.polylines(frame, [lip_points["outer"].astype(np.int32)],
                      True, (0, 255, 128), 1)
        cv2.polylines(frame, [lip_points["inner"].astype(np.int32)],
                      True, (0, 200, 255), 1)
        return frame

    def release(self):
        self.face_mesh.close()