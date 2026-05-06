# pipeline.py — Orchestrates STT → LLM → TTS in a loop
from src.voice.stt import SpeechToText
from src.voice.llm import LLMAgent
from src.voice.tts import TextToSpeech
from src.utils.logger import get_logger
import time

logger = get_logger("Pipeline")

EXIT_PHRASES = {"quit", "exit", "stop", "goodbye", "bye"}

class VoicePipeline:
    def __init__(self):
        logger.info("Initializing voice pipeline...")
        self.stt = SpeechToText()
        self.llm = LLMAgent()
        self.tts = TextToSpeech()
        logger.info("Pipeline ready.")

    def run_once(self) -> bool:
        """Run one full listen → respond cycle. Returns False to stop."""
        t0 = time.time()

        # 1. Listen
        user_text = self.stt.listen()
        if not user_text.strip():
            logger.info("No speech detected, skipping.")
            return True

        # 2. Check exit intent
        if any(phrase in user_text.lower() for phrase in EXIT_PHRASES):
            self.tts.speak("Goodbye! Have a great day.")
            return False

        # 3. LLM
        reply = self.llm.respond(user_text)

        # 4. Speak
        self.tts.speak(reply)

        elapsed = time.time() - t0
        logger.info(f"Round-trip latency: {elapsed:.2f}s")
        return True

    def run(self):
        """Continuous loop until user says exit phrase."""
        self.tts.speak("Hello! I'm your AI support agent. How can I help you today?")
        logger.info("Starting voice loop. Say 'quit' or 'exit' to stop.")
        while True:
            try:
                if not self.run_once():
                    break
            except KeyboardInterrupt:
                logger.info("Interrupted by user.")
                break
            except Exception as e:
                logger.error(f"Pipeline error: {e}")
                self.tts.speak("Sorry, something went wrong. Please try again.")