# agents/sound_agent.py
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("SoundAgent")

_detector = None

def sound_node(state: AgentState) -> AgentState:
    global _detector
    try:
        from src.sound.detector import SoundDetector
        from src.utils.audio_utils import record_chunk

        if _detector is None:
            _detector = SoundDetector()

        audio = record_chunk(duration=2.0)
        event = _detector.detect(audio)

        reply = (
            f"I detected a {event.label} sound "
            f"with {event.confidence:.0%} confidence."
        )
        logger.info(f"SoundAgent: {event.label}")
        return {
            **state,
            "agent_response": reply,
            "sound_event"   : {
                "label"     : event.label,
                "confidence": event.confidence
            },
            "agent_trace"   : state.get("agent_trace", []) + [
                {"agent": "sound", "event": event.label}
            ]
        }
    except Exception as e:
        logger.error(f"Sound error: {e}")
        return {
            **state,
            "agent_response": "I could not detect any sound right now.",
            "error"         : str(e)
        }