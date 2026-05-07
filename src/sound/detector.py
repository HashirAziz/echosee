# detector.py — Sound Event Detection using librosa features
import numpy as np
import librosa
from src.utils.audio_utils import record_chunk, energy, normalize
from src.utils.logger import get_logger
from config import SAMPLE_RATE

logger = get_logger("SoundDetector")

# --- Rule-based classifier using audio features ---
# No heavy ML model needed for prototype — works offline instantly

SILENCE_THRESHOLD = 0.01   # RMS below this = silence

class SoundEvent:
    """Holds a detected sound event result."""
    def __init__(self, label: str, confidence: float, features: dict):
        self.label      = label
        self.confidence = confidence
        self.features   = features

    def __repr__(self):
        return f"SoundEvent(label={self.label}, confidence={self.confidence:.2f})"


class SoundDetector:
    def __init__(self):
        logger.info("SoundDetector initialized (librosa feature-based).")

    def extract_features(self, audio: np.ndarray) -> dict:
        """Extract librosa features from raw audio."""
        audio = normalize(audio)

        # MFCCs — voice/speech fingerprint
        mfccs       = librosa.feature.mfcc(y=audio, sr=SAMPLE_RATE, n_mfcc=13)
        mfcc_mean   = np.mean(mfccs, axis=1)
        mfcc_std    = np.std(mfccs, axis=1)

        # Spectral features
        spec_centroid   = float(np.mean(librosa.feature.spectral_centroid(y=audio, sr=SAMPLE_RATE)))
        spec_rolloff    = float(np.mean(librosa.feature.spectral_rolloff(y=audio, sr=SAMPLE_RATE)))
        spec_bandwidth  = float(np.mean(librosa.feature.spectral_bandwidth(y=audio, sr=SAMPLE_RATE)))
        zero_cross_rate = float(np.mean(librosa.feature.zero_crossing_rate(y=audio)))

        # Tempo / rhythm
        tempo, _ = librosa.beat.beat_track(y=audio, sr=SAMPLE_RATE)
        tempo = float(np.asarray(tempo).flat[0])



        # RMS energy
        rms = energy(audio)

        return {
            "mfcc_mean"       : mfcc_mean,
            "mfcc_std"        : mfcc_std,
            "spec_centroid"   : spec_centroid,
            "spec_rolloff"    : spec_rolloff,
            "spec_bandwidth"  : spec_bandwidth,
            "zero_cross_rate" : zero_cross_rate,
            "tempo"           : float(tempo),
            "rms"             : rms,
        }

    def classify(self, features: dict) -> tuple[str, float]:
        """
        Rule-based classification using audio features.
        Returns (label, confidence).
        """
        rms   = features["rms"]
        zcr   = features["zero_cross_rate"]
        sc    = features["spec_centroid"]
        sr    = features["spec_rolloff"]
        tempo = features["tempo"]

        # Silence
        if rms < SILENCE_THRESHOLD:
            return "silence", 0.99

        # Horn / car horn — high energy, mid-high centroid, low ZCR, no tempo
        if rms > 0.15 and 1500 < sc < 4000 and zcr < 0.08 and tempo < 60:
            return "horn", 0.80

        # Alarm — high energy, very high centroid, rhythmic, high rolloff
        if rms > 0.10 and sc > 3500 and sr > 5000 and tempo > 80:
            return "alarm", 0.78

        # Speech — moderate energy, mid centroid, moderate-high ZCR
        if 0.01 < rms < 0.25 and 500 < sc < 3000 and 0.04 < zcr < 0.20:
            return "speech", 0.75

        # Music — moderate energy, high centroid, clear tempo
        if rms > 0.05 and sc > 2000 and tempo > 70:
            return "music", 0.72

        # Knock / impact — short burst of high energy, low ZCR
        if rms > 0.12 and zcr < 0.05 and sc < 2000:
            return "knock", 0.70

        return "unknown", 0.50

    def detect(self, audio: np.ndarray = None) -> SoundEvent:
        """Detect sound from audio array or record from mic."""
        if audio is None:
            audio = record_chunk(duration=2.0)

        features = self.extract_features(audio)
        label, confidence = self.classify(features)

        event = SoundEvent(label, confidence, features)
        logger.info(f"Detected: {event}")
        return event

    def run_continuous(self, callback=None, duration: float = 2.0):
        """
        Continuously detect sounds in a loop.
        callback(event: SoundEvent) called on each detection.
        """
        logger.info("Starting continuous sound detection. Ctrl+C to stop.")
        while True:
            try:
                event = self.detect()
                if event.label != "silence":
                    logger.info(f"EVENT: [{event.label.upper()}] confidence={event.confidence:.2f}")
                    if callback:
                        callback(event)
            except KeyboardInterrupt:
                logger.info("Sound detection stopped.")
                break