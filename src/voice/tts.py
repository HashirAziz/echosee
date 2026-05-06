# tts.py — Text-to-Speech using edge-tts (online, high quality)
#           Falls back to pyttsx3 (offline) if edge-tts fails
import asyncio, tempfile, os
import sounddevice as sd
import soundfile as sf
from config import TTS_VOICE
from src.utils.logger import get_logger

logger = get_logger("TTS")

class TextToSpeech:
    def __init__(self):
        self.voice = TTS_VOICE
        self._test_edge_tts()

    def _test_edge_tts(self):
        try:
            import edge_tts
            self.engine = "edge-tts"
            logger.info("TTS engine: edge-tts (online)")
        except ImportError:
            self.engine = "pyttsx3"
            logger.info("TTS engine: pyttsx3 (offline fallback)")

    def speak(self, text: str):
        """Convert text to speech and play it."""
        if self.engine == "edge-tts":
            asyncio.run(self._speak_edge(text))
        else:
            self._speak_pyttsx3(text)

    async def _speak_edge(self, text: str):
        import edge_tts
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            tmp_path = f.name
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(tmp_path)
            self._play_audio(tmp_path)
        finally:
            os.unlink(tmp_path)

    def _speak_pyttsx3(self, text: str):
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)
        engine.say(text)
        engine.runAndWait()

    def _play_audio(self, path: str):
        data, sr = sf.read(path)
        sd.play(data, sr)
        sd.wait()
        logger.info("Audio playback complete.")