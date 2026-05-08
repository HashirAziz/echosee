# lip_reader.py — Lip state analysis using OpenCV (no MediaPipe)
import cv2
import numpy as np
import time
from collections import deque
from src.lipreading.face_detect import FaceDetector
from src.utils.logger import get_logger

logger = get_logger("LipReader")

# MAR thresholds (variance-based, 0.0 - 1.0)
MAR_SILENT   = 0.10
MAR_MOVING   = 0.20
MAR_SPEAKING = 0.40


class LipState:
    SILENT   = "silent"
    MOVING   = "moving"
    SPEAKING = "speaking"


class LipReader:
    def __init__(self):
        self.detector     = FaceDetector()
        self.mar_history  = deque(maxlen=10)
        self.state_history= deque(maxlen=30)
        self.caption      = "[ Initializing... ]"
        self.speak_start  = None
        self.speak_frames = 0
        logger.info("LipReader initialized (OpenCV mode).")

    def _smooth_mar(self, mar: float) -> float:
        self.mar_history.append(mar)
        return float(np.mean(self.mar_history))

    def _mar_to_state(self, mar: float) -> str:
        if mar < MAR_SILENT:
            return LipState.SILENT
        elif mar < MAR_MOVING:
            return LipState.MOVING
        else:
            return LipState.SPEAKING

    def _update_caption(self, state: str, mouth_open: bool) -> str:
        self.state_history.append(state)

        if state == LipState.SPEAKING or mouth_open:
            if self.speak_start is None:
                self.speak_start  = time.time()
                self.speak_frames = 0
            self.speak_frames += 1
            duration = time.time() - self.speak_start

            if duration < 1.0:
                self.caption = "[ Speaking... ]"
            elif duration < 3.0:
                self.caption = "[ Active speech detected ]"
            else:
                self.caption = "[ Extended speech ]"

        elif state == LipState.MOVING:
            self.caption = "[ Lip movement ]"

        else:
            if self.speak_start is not None:
                self.caption     = "[ Speech ended ]"
                self.speak_start = None
                self.speak_frames = 0
            else:
                self.caption = "[ Silent ]"

        return self.caption

    def process_frame(self, frame: np.ndarray) -> dict:
        result = self.detector.detect_face_and_mouth(frame)

        if not result.get("detected"):
            cv2.putText(frame, "No face detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
            return {
                "mar"    : 0.0,
                "state"  : LipState.SILENT,
                "caption": "No face detected",
                "frame"  : frame
            }

        mar        = self._smooth_mar(result["mar_approx"])
        state      = self._mar_to_state(mar)
        mouth_open = result["mouth_open"]
        caption    = self._update_caption(state, mouth_open)

        frame = self.detector.draw_overlay(frame, result)
        self._draw_hud(frame, mar, state, caption)

        return {
            "mar"    : mar,
            "state"  : state,
            "caption": caption,
            "frame"  : frame
        }

    def _draw_hud(self, frame, mar, state, caption):
        h, w = frame.shape[:2]
        color_map = {
            LipState.SILENT  : (120, 120, 120),
            LipState.MOVING  : (0,   200, 255),
            LipState.SPEAKING: (0,   255, 128),
        }
        color = color_map.get(state, (255, 255, 255))

        # MAR bar
        cv2.rectangle(frame, (10, h-55), (210, h-35), (30,30,30), -1)
        bar_w = int(min(mar, 1.0) * 200)
        cv2.rectangle(frame, (10, h-55), (10+bar_w, h-35), color, -1)
        cv2.putText(frame, f"MAR: {mar:.3f}", (10, h-38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255,255,255), 1)

        # State
        cv2.putText(frame, f"State: {state}", (10, h-15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

        # Caption banner
        cv2.rectangle(frame, (0,0), (w, 48), (20,20,20), -1)
        cv2.putText(frame, caption, (10, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255,220,50), 2)

    def run(self, camera_index: int = 0):
        """Standalone OpenCV window — for testing only."""
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            logger.error(f"Cannot open camera {camera_index}")
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        logger.info("Lip reading started. Press Q to quit.")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            result = self.process_frame(frame)
            cv2.imshow("EchoSee — Lip Reading", result["frame"])
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        cap.release()
        cv2.destroyAllWindows()

    def release(self):
        self.detector.release()