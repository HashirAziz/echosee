# config.py — Central config for all modules
import os

from dotenv import load_dotenv
os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"

load_dotenv()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL   = "gpt-4o-mini"        # swap to gpt-4o for higher quality

# STT (Whisper)
WHISPER_MODEL  = "small"               # tiny | base | small | medium | large
WHISPER_DEVICE = "cpu"                # or "cuda" if you have GPU

# TTS
TTS_ENGINE     = "edge-tts"           # edge-tts (online) | pyttsx3 (offline)
TTS_VOICE      = "en-US-JennyNeural"

# Audio
SAMPLE_RATE    = 16000
CHANNELS       = 1
CHUNK_DURATION = 8                    # seconds per recording chunk

# Sound detection
SOUND_CLASSES  = ["speech", "horn", "alarm", "music", "noise"]

# Paths
MODELS_DIR     = "models"
DATA_DIR       = "data"