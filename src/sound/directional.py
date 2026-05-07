# directional.py — 360° Directional Audio Awareness (simulated)
# Real hardware needs a mic array; this simulates direction from stereo/mono cues

import numpy as np
import sounddevice as sd
from src.utils.audio_utils import record_stereo_chunk, record_chunk, energy
from src.utils.logger import get_logger
from config import SAMPLE_RATE

logger = get_logger("Directional")

DIRECTIONS = ["front", "front-right", "right", "back-right",
              "back",  "back-left",   "left",  "front-left"]

class DirectionResult:
    def __init__(self, direction: str, angle_deg: float, confidence: float):
        self.direction  = direction
        self.angle_deg  = angle_deg      # 0=front, 90=right, 180=back, 270=left
        self.confidence = confidence

    def __repr__(self):
        return (f"Direction({self.direction}, "
                f"{self.angle_deg:.0f}°, conf={self.confidence:.2f})")


class DirectionalAudio:
    def __init__(self):
        self._check_stereo()
        logger.info("DirectionalAudio initialized.")

    def _check_stereo(self):
        """Check if stereo recording is available."""
        try:
            test = sd.rec(int(0.1 * SAMPLE_RATE),
                          samplerate=SAMPLE_RATE,
                          channels=2, dtype="float32")
            sd.wait()
            self.stereo_available = True
            logger.info("Stereo mic available — using ILD estimation.")
        except Exception:
            self.stereo_available = False
            logger.info("Mono mic only — using simulated directional cues.")

    # ------------------------------------------------------------------
    # STEREO PATH: Interaural Level Difference (ILD)
    # ------------------------------------------------------------------
    def _analyze_stereo(self, audio: np.ndarray) -> DirectionResult:
        """
        Estimate direction from stereo audio using ILD.
        audio shape: (samples, 2)
        """
        left  = audio[:, 0]
        right = audio[:, 1]

        e_left  = energy(left)
        e_right = energy(right)
        total   = e_left + e_right

        if total < 1e-6:
            return DirectionResult("unknown", 0.0, 0.0)

        # ILD ratio: -1 = full left, +1 = full right
        ild = (e_right - e_left) / total

        # Map ILD to angle (0° front, 90° right, 180° back, 270° left)
        # Simple linear mapping for prototype
        if abs(ild) < 0.05:
            angle = 0.0        # front (center)
            conf  = 0.90
        elif ild > 0:
            angle = ild * 90   # right hemisphere
            conf  = min(0.85, abs(ild) + 0.5)
        else:
            angle = 360 + ild * 90   # left hemisphere
            conf  = min(0.85, abs(ild) + 0.5)

        direction = self._angle_to_label(angle)
        return DirectionResult(direction, angle, conf)

    # ------------------------------------------------------------------
    # MONO PATH: Spectral + energy simulation
    # ------------------------------------------------------------------
    def _simulate_direction(self, audio: np.ndarray) -> DirectionResult:
        """
        Simulate direction from mono audio using spectral cues.
        High freq = front (HRTFs boost highs for frontal sounds).
        Low freq dominant = rear/side.
        """
        from scipy.signal import welch
        freqs, psd = welch(audio, fs=SAMPLE_RATE, nperseg=512)

        low_mask  = freqs < 1000
        high_mask = freqs > 4000

        low_power  = float(np.sum(psd[low_mask]))
        high_power = float(np.sum(psd[high_mask]))
        total      = low_power + high_power + 1e-9

        hf_ratio = high_power / total   # high = front, low = rear

        if hf_ratio > 0.45:
            angle, direction = 0.0, "front"
            conf = hf_ratio
        elif hf_ratio > 0.30:
            angle, direction = 45.0, "front-right"
            conf = 0.60
        elif hf_ratio > 0.20:
            angle, direction = 90.0, "right"
            conf = 0.55
        else:
            angle, direction = 180.0, "back"
            conf = 0.50

        # Add slight randomness to simulate natural variation
        angle = float(np.clip(angle + np.random.normal(0, 10), 0, 359))
        direction = self._angle_to_label(angle)

        return DirectionResult(direction, angle, conf)

    def _angle_to_label(self, angle: float) -> str:
        """Convert 0-360° angle to human-readable direction label."""
        angle = angle % 360
        idx   = int((angle + 22.5) / 45) % 8
        return DIRECTIONS[idx]

    def analyze(self, audio: np.ndarray = None) -> DirectionResult:
        """Analyze direction from audio. Records from mic if not provided."""
        if audio is None:
            if self.stereo_available:
                audio = record_stereo_chunk(duration=2.0)
            else:
                audio = record_chunk(duration=2.0)

        if self.stereo_available and audio.ndim == 2:
            result = self._analyze_stereo(audio)
        else:
            result = self._simulate_direction(audio.flatten())

        logger.info(f"Direction: {result}")
        return result

    def run_continuous(self, callback=None):
        """Continuously analyze direction. callback(result: DirectionResult)."""
        logger.info("Starting directional monitoring. Ctrl+C to stop.")
        while True:
            try:
                result = self.analyze()
                if result.confidence > 0.4:
                    logger.info(
                        f"DIRECTION: {result.direction.upper()} "
                        f"({result.angle_deg:.0f}°) conf={result.confidence:.2f}"
                    )
                    if callback:
                        callback(result)
            except KeyboardInterrupt:
                logger.info("Directional monitoring stopped.")
                break