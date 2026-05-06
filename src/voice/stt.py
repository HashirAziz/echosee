# stt.py — Speech-to-Text using faster-whisper
import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile, os
from faster_whisper import WhisperModel
from config import WHISPER_MODEL, WHISPER_DEVICE, SAMPLE_RATE, CHUNK_DURATION
from src.utils.logger import get_logger

logger = get_logger("STT")

class SpeechToText:
    def __init__(self):
        logger.info(f"Loading Whisper model: {WHISPER_MODEL} on {WHISPER_DEVICE}")
        self.model = WhisperModel(
            WHISPER_MODEL,
            device=WHISPER_DEVICE,
            compute_type="int8"      # fast + low memory; use float16 on GPU
        )
        logger.info("Whisper ready.")

    def record_audio(self) -> np.ndarray:
        """Record audio from microphone for CHUNK_DURATION seconds."""
        logger.info(f"Recording for {CHUNK_DURATION}s — speak now...")
        audio = sd.rec(
            int(CHUNK_DURATION * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )
        sd.wait()
        logger.info("Recording done.")
        return audio.flatten()

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe numpy audio array to text."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = f.name
            sf.write(tmp_path, audio, SAMPLE_RATE)

        try:
            segments, _ = self.model.transcribe(tmp_path, language="en")
            text = " ".join(seg.text.strip() for seg in segments)
            logger.info(f"Transcribed: {text}")
            return text
        finally:
            os.unlink(tmp_path)

    def listen(self) -> str:
        """Single call: record → transcribe → return text."""
        audio = self.record_audio()
        return self.transcribe(audio)