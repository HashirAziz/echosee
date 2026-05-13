# agents/rag_agent.py
from graph.state import AgentState
from rag.pipeline import RAGPipeline
from src.utils.logger import get_logger

logger   = get_logger("RAGAgent")
_pipeline = None

def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = RAGPipeline()
    return _pipeline

def rag_node(state: AgentState) -> AgentState:
    try:
        result = _get_pipeline().query(state.get("user_input", ""))
        docs   = [d.page_content[:200] for d in result.get("docs", [])]
        logger.info(f"RAGAgent retrieved {len(docs)} docs.")
        return {
            **state,
            "agent_response": result["answer"],
            "retrieved_docs": docs,
            "rag_context"   : result["answer"],
            "agent_trace"   : state.get("agent_trace", []) + [
                {"agent": "rag", "sources": result.get("sources", [])}
            ]
        }
    except Exception as e:
        logger.error(f"RAG error: {e}")
        return {**state, "agent_response": f"RAG error: {e}", "error": str(e)}