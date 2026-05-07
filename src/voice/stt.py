# stt.py — Whisper STT with Voice Activity Detection (VAD)
import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile, os
from faster_whisper import WhisperModel
from config import WHISPER_MODEL, WHISPER_DEVICE, SAMPLE_RATE
from src.utils.logger import get_logger

logger = get_logger("STT")

# VAD settings
SILENCE_THRESHOLD  = 0.01     # RMS below this = silence
SILENCE_TIMEOUT    = 1.5      # stop after 1.5s of silence
MAX_DURATION       = 15.0     # never record more than 15s
MIN_DURATION       = 0.5      # ignore clips shorter than 0.5s
CHUNK_SIZE         = 512      # samples per VAD check


class SpeechToText:
    def __init__(self):
        logger.info(f"Loading Whisper [{WHISPER_MODEL}] on {WHISPER_DEVICE}...")
        self.model = WhisperModel(
            WHISPER_MODEL,
            device=WHISPER_DEVICE,
            compute_type="int8"
        )
        logger.info("Whisper ready.")

    def record_audio(self) -> np.ndarray | None:
        """
        Smart VAD recording:
        - Starts capturing when you speak
        - Stops automatically after silence
        - Never cuts you off mid-sentence
        """
        logger.info("Listening... (speak now)")

        audio_chunks   = []
        silent_chunks  = 0
        speaking       = False
        total_samples  = 0

        # Silence chunks needed before we stop
        silence_limit = int((SILENCE_TIMEOUT * SAMPLE_RATE) / CHUNK_SIZE)
        max_chunks    = int((MAX_DURATION    * SAMPLE_RATE) / CHUNK_SIZE)
        min_chunks    = int((MIN_DURATION    * SAMPLE_RATE) / CHUNK_SIZE)

        with sd.InputStream(samplerate=SAMPLE_RATE,
                            channels=1,
                            dtype="float32",
                            blocksize=CHUNK_SIZE) as stream:
            while total_samples < max_chunks:
                chunk, _ = stream.read(CHUNK_SIZE)
                chunk    = chunk.flatten()
                rms      = float(np.sqrt(np.mean(chunk ** 2)))

                if rms > SILENCE_THRESHOLD:
                    # Sound detected
                    if not speaking:
                        logger.info("Speech detected — recording...")
                        speaking = True
                    audio_chunks.append(chunk)
                    silent_chunks = 0
                    total_samples += 1

                elif speaking:
                    # Was speaking, now silent
                    audio_chunks.append(chunk)   # keep trailing silence
                    silent_chunks += 1
                    total_samples += 1

                    if silent_chunks >= silence_limit:
                        logger.info("Silence detected — stopping.")
                        break

        if not audio_chunks or total_samples < min_chunks:
            logger.info("No speech detected.")
            return None

        audio = np.concatenate(audio_chunks)
        logger.info(f"Recorded {len(audio)/SAMPLE_RATE:.1f}s of audio.")
        return audio

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe numpy audio to text with better Whisper settings."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = f.name
            sf.write(tmp_path, audio, SAMPLE_RATE)
        try:
            segments, info = self.model.transcribe(
                tmp_path,
                language           = "en",
                beam_size          = 5,       # was default 1 — better accuracy
                best_of            = 5,       # pick best of 5 candidates
                temperature        = 0.0,     # deterministic — no hallucination
                vad_filter         = True,    # Whisper's built-in VAD on top
                vad_parameters     = {
                    "min_silence_duration_ms": 500,
                    "threshold"              : 0.45
                },
                condition_on_previous_text = True   # better sentence continuity
            )
            text = " ".join(seg.text.strip() for seg in segments)
            logger.info(f"Transcribed: '{text}'")
            return text
        finally:
            os.unlink(tmp_path)

    def listen(self) -> str:
        """Full pipeline: VAD record → transcribe → return text."""
        audio = self.record_audio()
        if audio is None:
            return ""
        return self.transcribe(audio)