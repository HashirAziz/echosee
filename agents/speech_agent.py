# agents/speech_agent.py
from graph.state import AgentState
from src.utils.logger import get_logger
logger = get_logger("SpeechAgent")

def speech_node(state: AgentState) -> AgentState:
    """Receives pre-transcribed text from UI layer."""
    user_input = state.get("user_input", "")
    logger.info(f"SpeechAgent received: {user_input}")
    return {
        **state,
        "transcript"  : user_input,
        "agent_trace" : state.get("agent_trace", []) + [
            {"agent": "speech", "transcript": user_input}
        ]
    }