# main.py — Entry point
from src.voice.pipeline import VoicePipeline

if __name__ == "__main__":
    pipeline = VoicePipeline()
    pipeline.run()