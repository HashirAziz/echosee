# tools/sound_tool.py — LangChain tool wrapping EchoSee sound detector
from langchain_core.tools import tool
from src.utils.audio_utils import record_chunk
from src.sound.detector import SoundDetector
import json

_detector = None

def _get_detector():
    global _detector
    if _detector is None:
        _detector = SoundDetector()
    return _detector

@tool
def detect_sound_event(duration: float = 2.0) -> str:
    """
    Record audio from microphone and detect sound event type.
    Returns event label, confidence, and direction.
    Use when user asks about environmental sounds.
    """
    try:
        audio  = record_chunk(duration=duration)
        event  = _get_detector().detect(audio)
        result = {
            "event"     : event.label,
            "confidence": round(event.confidence, 2),
            "features"  : {
                "rms"             : round(event.features.get("rms", 0), 4),
                "spec_centroid"   : round(event.features.get("spec_centroid", 0), 2),
                "zero_cross_rate" : round(event.features.get("zero_cross_rate", 0), 4),
            }
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})