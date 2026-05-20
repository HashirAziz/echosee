# agents/tts_agent.py — passthrough only, voice_worker handles TTS
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("TTSAgent")

def tts_node(state: AgentState) -> AgentState:
    """
    TTS is handled directly in voice_worker for auto-play.
    This node is a passthrough to keep the graph intact.
    """
    logger.info("TTS node — passthrough (handled by voice_worker).")
    return {
        **state,
        "agent_trace": state.get("agent_trace", []) + [
            {"agent": "tts", "status": "handled_by_worker"}
        ]
    }