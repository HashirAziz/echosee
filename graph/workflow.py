# graph/workflow.py — LangGraph multi-agent workflow
from langgraph.graph import StateGraph, END
from graph.state  import AgentState
from graph.router import classify_intent, route_decision
from agents.speech_agent    import speech_node
from agents.reasoning_agent import reasoning_node
from agents.rag_agent       import rag_node
from agents.tool_agent      import tool_node
from agents.sound_agent     import sound_node
from agents.memory_agent    import memory_node
from agents.tts_agent       import tts_node
from src.utils.logger       import get_logger

logger = get_logger("Workflow")

def build_graph() -> StateGraph:
    """
    Build and compile the full LangGraph multi-agent workflow.
    Returns a compiled runnable graph.
    """
    graph = StateGraph(AgentState)

    # ── Register all nodes ───────────────────────────────────────────
    graph.add_node("speech",    speech_node)
    graph.add_node("router",    classify_intent)
    graph.add_node("reasoning", reasoning_node)
    graph.add_node("rag",       rag_node)
    graph.add_node("tool",      tool_node)
    graph.add_node("sound",     sound_node)
    graph.add_node("memory",    memory_node)
    graph.add_node("tts",       tts_node)

    # ── Entry point ──────────────────────────────────────────────────
    graph.set_entry_point("speech")

    # ── Linear edges ────────────────────────────────────────────────
    graph.add_edge("speech", "router")

    # ── Conditional routing from router ─────────────────────────────
    graph.add_conditional_edges(
        "router",
        route_decision,
        {
            "reasoning": "reasoning",
            "rag"      : "rag",
            "tool"     : "tool",
            "sound"    : "sound",
        }
    )

    # ── All agents converge to memory → tts → END ───────────────────
    graph.add_edge("reasoning", "memory")
    graph.add_edge("rag",       "memory")
    graph.add_edge("tool",      "memory")
    graph.add_edge("sound",     "memory")
    graph.add_edge("memory",    "tts")
    graph.add_edge("tts",       END)

    compiled = graph.compile()
    logger.info("LangGraph workflow compiled successfully.")
    return compiled

# Singleton — import this in backend
workflow = build_graph()