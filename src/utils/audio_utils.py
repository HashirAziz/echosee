# audio_utils.py — Shared audio helpers for sound module
import numpy as np
import sounddevice as sd
from config import SAMPLE_RATE

def record_chunk(duration: float = 2.0) -> np.ndarray:
    """Record a short audio chunk from mic."""
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    sd.wait()
    return audio.flatten()

def record_stereo_chunk(duration: float = 2.0) -> np.ndarray:
    """Record stereo chunk — used for directional simulation."""
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=2,
        dtype="float32"
    )
    sd.wait()
    return audio   # shape: (samples, 2)

def normalize(audio: np.ndarray) -> np.ndarray:
    """Normalize audio to [-1, 1]."""
    peak = np.max(np.abs(audio))
    return audio / peak if peak > 0 else audio

def energy(audio: np.ndarray) -> float:
    """RMS energy of audio signal."""
    return float(np.sqrt(np.mean(audio ** 2)))