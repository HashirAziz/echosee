# src/voice/stt.py
import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile, os
from faster_whisper import WhisperModel
from config import WHISPER_MODEL, WHISPER_DEVICE, SAMPLE_RATE
from src.utils.logger import get_logger

logger = get_logger("STT")

# VAD settings
SILENCE_THRESHOLD  = 0.008    # lower = picks up quieter speech
SILENCE_TIMEOUT    = 1.2      # wait longer before cutting off
MAX_DURATION       = 20.0     # allow longer questions
MIN_DURATION       = 0.5
CHUNK_SIZE         = 256      # smaller chunks = more responsive VAD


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
        VAD-based recording.
        Waits for speech, records until silence, returns audio.
        """
        logger.info("Listening... (speak now)")

        audio_chunks  = []
        silent_chunks = 0
        speaking      = False
        total_samples = 0

        silence_limit = int((SILENCE_TIMEOUT * SAMPLE_RATE) / CHUNK_SIZE)
        max_chunks    = int((MAX_DURATION    * SAMPLE_RATE) / CHUNK_SIZE)
        min_chunks    = int((MIN_DURATION    * SAMPLE_RATE) / CHUNK_SIZE)

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=CHUNK_SIZE
        ) as stream:
            while total_samples < max_chunks:
                chunk, _ = stream.read(CHUNK_SIZE)
                chunk    = chunk.flatten()
                rms      = float(np.sqrt(np.mean(chunk ** 2)))

                if rms > SILENCE_THRESHOLD:
                    if not speaking:
                        logger.info("Speech detected — recording...")
                        speaking = True
                    audio_chunks.append(chunk)
                    silent_chunks = 0
                    total_samples += 1
                elif speaking:
                    audio_chunks.append(chunk)
                    silent_chunks += 1
                    total_samples += 1
                    if silent_chunks >= silence_limit:
                        logger.info("Silence — stopping.")
                        break

        if not audio_chunks or total_samples < min_chunks:
            return None

        audio = np.concatenate(audio_chunks)
        duration = len(audio) / SAMPLE_RATE
        logger.info(f"Recorded {duration:.1f}s")
        return audio

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe with best accuracy settings."""
        with tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False
        ) as f:
            tmp_path = f.name
            sf.write(tmp_path, audio, SAMPLE_RATE)

        try:
            segments, info = self.model.transcribe(
                tmp_path,
                language                   = "en",
                beam_size                  = 5,
                best_of                    = 5,
                temperature                = [0.0, 0.2, 0.4],  # retry on low confidence
                vad_filter                 = True,
                vad_parameters             = {
                    "min_silence_duration_ms": 500,
                    "threshold"              : 0.35,            # lower = catches more speech
                    "speech_pad_ms"          : 400,             # pad edges of speech
                },
                condition_on_previous_text = True,
                word_timestamps            = False,
                no_speech_threshold        = 0.4,               # reject very uncertain segments
                compression_ratio_threshold= 2.4,
                log_prob_threshold         = -1.0,
            )
            text = " ".join(seg.text.strip() for seg in segments)
            logger.info(f"Transcribed: '{text}'")
            return text.strip()
        finally:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

    def listen(self) -> str:
        audio = self.record_audio()
        if audio is None:
            return ""
        return self.transcribe(audio)