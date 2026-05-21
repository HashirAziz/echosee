# config.py — Central config for all modules
import os
from dotenv import load_dotenv

os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
load_dotenv()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL   = "gpt-4o-mini"

# STT (Whisper) — GPU
WHISPER_MODEL   = "medium"      # medium fits in 6GB VRAM easily
WHISPER_DEVICE  = "cuda"        # GPU acceleration
WHISPER_COMPUTE = "float16"     # fastest on GTX 1660 Ti

# TTS
TTS_ENGINE = "edge-tts"
TTS_VOICE  = "en-US-JennyNeural"

# Audio
SAMPLE_RATE    = 16000
CHANNELS       = 1
CHUNK_DURATION = 8

# Sound detection
SOUND_CLASSES = ["speech", "horn", "alarm", "music", "noise"]

# Paths
MODELS_DIR = "models"
DATA_DIR   = "data"