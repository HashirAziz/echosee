# backend/agent_runner.py — Clean interface between Streamlit and LangGraph
from graph.workflow import workflow
from graph.state    import AgentState
from src.utils.logger import get_logger
import uuid, time

logger = get_logger("AgentRunner")

def run_agent(user_input: str, session_id: str = "default") -> dict:
    """
    Single entry point called by Streamlit.
    Returns full result dict including response, trace, audio path.
    """
    if not user_input.strip():
        return {"response": "", "trace": [], "audio_path": None}

    initial_state: AgentState = {
        "messages"       : [],
        "user_input"     : user_input,
        "agent_response" : "",
        "intent"         : "",
        "next_agent"     : "",
        "audio_path"     : None,
        "transcript"     : "",
        "sound_event"    : None,
        "retrieved_docs" : None,
        "rag_context"    : None,
        "memory_context" : None,
        "tool_output"    : None,
        "agent_trace"    : [],
        "session_id"     : session_id,
        "error"          : None,
    }

    t0 = time.time()
    try:
        result  = workflow.invoke(initial_state)
        elapsed = round(time.time() - t0, 2)
        logger.info(f"Workflow complete in {elapsed}s | "
                    f"intent={result.get('intent')} | "
                    f"agent={result.get('next_agent')}")
        return {
            "response"      : result.get("agent_response", ""),
            "intent"        : result.get("intent", "general"),
            "next_agent"    : result.get("next_agent", ""),
            "audio_path"    : result.get("audio_path"),
            "trace"         : result.get("agent_trace", []),
            "retrieved_docs": result.get("retrieved_docs", []),
            "sound_event"   : result.get("sound_event"),
            "latency"       : elapsed,
            "error"         : result.get("error"),
        }
    except Exception as e:
        logger.error(f"Workflow error: {e}")
        return {
            "response"  : "System error. Please try again.",
            "trace"     : [{"agent": "system", "error": str(e)}],
            "audio_path": None,
            "error"     : str(e),
        }