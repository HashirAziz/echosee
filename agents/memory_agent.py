# agents/memory_agent.py
from graph.state import AgentState
from memory.conversation import EchoSeeMemory
from src.utils.logger import get_logger

logger  = get_logger("MemoryAgent")
_memory = None

def _get_memory(session_id: str):
    global _memory
    if _memory is None:
        _memory = EchoSeeMemory(session_id=session_id)
    return _memory

def memory_node(state: AgentState) -> AgentState:
    try:
        mem   = _get_memory(state.get("session_id", "default"))
        human = state.get("user_input", "")
        ai    = state.get("agent_response", "")
        if human and ai:
            mem.add_interaction(human, ai)
        context = mem.get_context_string()
        logger.info("Memory updated.")
        return {
            **state,
            "memory_context": context,
            "agent_trace"   : state.get("agent_trace", []) + [
                {"agent": "memory", "stored": True}
            ]
        }
    except Exception as e:
        logger.error(f"Memory error: {e}")
        return {**state, "error": str(e)}