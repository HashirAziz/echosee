# lip_reader.py — Lip state analysis + caption generation
import cv2
import numpy as np
import time
from collections import deque
from src.lipreading.face_detect import FaceDetector
from src.utils.logger import get_logger

logger = get_logger("LipReader")

# MAR thresholds (tune based on your face / camera distance)
MAR_CLOSED    = 0.03   # lips closed / silent
MAR_SLIGHTLY  = 0.06   # slight movement
MAR_OPEN      = 0.10   # clearly speaking
MAR_WIDE      = 0.18   # wide open (vowel A/O)

# Smoothing window for MAR values
SMOOTH_WINDOW = 8


class LipState:
    SILENT   = "silent"
    MOVING   = "moving"
    SPEAKING = "speaking"
    WIDE     = "wide open"


class LipReader:
    def __init__(self):
        self.detector     = FaceDetector()
        self.mar_history  = deque(maxlen=SMOOTH_WINDOW)
        self.state_history= deque(maxlen=30)      # last 30 frames for pattern
        self.caption      = ""
        self.last_state   = LipState.SILENT
        self.speak_start  = None
        self.speak_frames = 0
        logger.info("LipReader initialized.")

    def _smooth_mar(self, mar: float) -> float:
        self.mar_history.append(mar)
        return float(np.mean(self.mar_history))

    def _mar_to_state(self, mar: float) -> str:
        if mar < MAR_CLOSED:
            return LipState.SILENT
        elif mar < MAR_SLIGHTLY:
            return LipState.MOVING
        elif mar < MAR_WIDE:
            return LipState.SPEAKING
        else:
            return LipState.WIDE

    def _update_caption(self, state: str):
        """
        Generate a simple caption based on mouth state transitions.
        Real lip reading needs a trained sequence model (LSTM/Transformer).
        This prototype gives live visual feedback of speaking activity.
        """
        self.state_history.append(state)
        states = list(self.state_history)

        if state in [LipState.SPEAKING, LipState.WIDE]:
            if self.speak_start is None:
                self.speak_start = time.time()
            self.speak_frames += 1
            duration = time.time() - self.speak_start

            if self.speak_frames > 5 and duration < 1.0:
                self.caption = "[ Speaking... ]"
            elif duration >= 1.0 and duration < 3.0:
                self.caption = "[ Talking — use STT for transcription ]"
            else:
                self.caption = "[ Extended speech detected ]"

        elif state == LipState.MOVING:
            self.caption = "[ Lip movement detected ]"

        else:  # silent
            if self.speak_start is not None:
                self.caption = "[ Speech ended ]"
                self.speak_start  = None
                self.speak_frames = 0
            elif not self.caption or self.caption == "[ Speech ended ]":
                self.caption = "[ Silent ]"

        return self.caption

    def process_frame(self, frame: np.ndarray) -> dict:
        """
        Process a single video frame.
        Returns dict with mar, state, caption, annotated frame.
        """
        results    = self.detector.detect(frame)
        landmarks  = self.detector.get_landmarks(results, frame.shape)

        if landmarks is None:
            # No face detected
            cv2.putText(frame, "No face detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
            return {"mar": 0.0, "state": LipState.SILENT,
                    "caption": "No face", "frame": frame}

        # Compute MAR
        raw_mar    = self.detector.compute_mar(landmarks)
        smooth_mar = self._smooth_mar(raw_mar)
        state      = self._mar_to_state(smooth_mar)
        caption    = self._update_caption(state)

        # Draw lip contours
        lip_pts = self.detector.get_lip_points(landmarks)
        frame   = self.detector.draw_lips(frame, lip_pts)

        # Overlay HUD
        self._draw_hud(frame, smooth_mar, state, caption)

        return {
            "mar"    : smooth_mar,
            "state"  : state,
            "caption": caption,
            "frame"  : frame
        }

    def _draw_hud(self, frame, mar, state, caption):
        h, w = frame.shape[:2]

        # State color
        color_map = {
            LipState.SILENT  : (120, 120, 120),
            LipState.MOVING  : (0,   200, 255),
            LipState.SPEAKING: (0,   255, 128),
            LipState.WIDE    : (0,   128, 255),
        }
        color = color_map.get(state, (255, 255, 255))

        # MAR bar background
        cv2.rectangle(frame, (10, h-60), (210, h-35), (30,30,30), -1)
        bar_w = int(min(mar / MAR_WIDE, 1.0) * 200)
        cv2.rectangle(frame, (10, h-60), (10+bar_w, h-35), color, -1)
        cv2.putText(frame, f"MAR: {mar:.3f}", (10, h-40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255,255,255), 1)

        # State label
        cv2.putText(frame, f"State: {state}", (10, h-15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

        # Caption banner at top
        cv2.rectangle(frame, (0, 0), (w, 50), (20, 20, 20), -1)
        cv2.putText(frame, caption, (10, 33),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 220, 50), 2)

    def run(self, camera_index: int = 0):
        """Run live lip reading from webcam. Press Q to quit."""
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            logger.error(f"Cannot open camera {camera_index}")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)

        logger.info("Lip reading started. Press Q to quit.")

        fps_time = time.time()
        frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                logger.error("Frame capture failed.")
                break

            result = self.process_frame(frame)
            frame_count += 1

            # FPS counter
            if time.time() - fps_time >= 1.0:
                fps = frame_count / (time.time() - fps_time)
                fps_time    = time.time()
                frame_count = 0
                cv2.putText(result["frame"], f"FPS: {fps:.1f}",
                            (result["frame"].shape[1]-90, 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180,180,180), 1)

            cv2.imshow("EchoSee — Lip Reading", result["frame"])

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()
        self.detector.release()
        logger.info("Lip reading stopped.")