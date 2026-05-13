# graph/state.py — LangGraph shared state schema
from typing import TypedDict, Annotated, Sequence, Optional
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    """
    Single state object passed between all LangGraph nodes.
    Each agent reads from and writes to this state.
    """
    # Core conversation
    messages        : Annotated[Sequence[BaseMessage], operator.add]
    user_input      : str
    agent_response  : str

    # Routing
    intent          : str        # "factual" | "command" | "sound" | "general"
    next_agent      : str        # which node runs next

    # Audio
    audio_path      : Optional[str]
    transcript      : str

    # Sound detection
    sound_event     : Optional[dict]

    # RAG
    retrieved_docs  : Optional[list]
    rag_context     : Optional[str]

    # Memory
    memory_context  : Optional[str]

    # Tool results
    tool_output     : Optional[str]

    # Metadata / tracing
    agent_trace     : list  # log every agent step
    session_id      : str
    error           : Optional[str]