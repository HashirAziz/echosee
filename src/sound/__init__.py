# src/sound/__init__.py — Combined sound awareness module
from src.sound.detector    import SoundDetector, SoundEvent
from src.sound.directional import DirectionalAudio, DirectionResult
from src.utils.audio_utils import record_chunk, record_stereo_chunk
from src.utils.logger      import get_logger
import threading

logger = get_logger("EchoSee")

class EchoSee:
    """
    Unified sound awareness system.
    Runs detector + directional in parallel threads.
    Fires a single callback with combined results.
    """
    def __init__(self):
        self.detector    = SoundDetector()
        self.directional = DirectionalAudio()
        self._running    = False

    def _combined_cycle(self, callback):
        """One cycle: record once, run both analyses, fire callback."""
        # Record shared audio chunk
        if self.directional.stereo_available:
            stereo = record_stereo_chunk(duration=2.0)
            mono   = stereo.mean(axis=1)
        else:
            mono   = record_chunk(duration=2.0)
            stereo = None

        event     = self.detector.detect(mono)
        direction = self.directional.analyze(stereo if stereo is not None else mono)

        if event.label != "silence":
            result = {
                "event"     : event.label,
                "confidence": event.confidence,
                "direction" : direction.direction,
                "angle"     : direction.angle_deg,
            }
            logger.info(
                f"[{event.label.upper()}] from {direction.direction.upper()} "
                f"({direction.angle_deg:.0f}°) — conf={event.confidence:.2f}"
            )
            if callback:
                callback(result)

    def run(self, callback=None):
        """Blocking continuous loop."""
        self._running = True
        logger.info("EchoSee running. Ctrl+C to stop.")
        while self._running:
            try:
                self._combined_cycle(callback)
            except KeyboardInterrupt:
                self._running = False
            except Exception as e:
                logger.error(f"EchoSee error: {e}")

    def stop(self):
        self._running = False