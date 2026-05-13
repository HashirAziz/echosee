# agents/tool_agent.py
import config
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from tools.utility_tools import web_search, get_current_datetime, read_text_file
from tools.sound_tool import detect_sound_event
from graph.state import AgentState
from src.utils.logger import get_logger
import os

logger = get_logger("ToolAgent")

_tools = [web_search, get_current_datetime, read_text_file, detect_sound_event]
_llm   = ChatOpenAI(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
_agent = create_react_agent(_llm, _tools)

def tool_node(state: AgentState) -> AgentState:
    try:
        result = _agent.invoke({"messages": [("human", state.get("user_input", ""))]})
        reply  = result["messages"][-1].content
        logger.info(f"ToolAgent: {reply[:60]}...")
        return {
            **state,
            "agent_response": reply,
            "tool_output"   : reply,
            "agent_trace"   : state.get("agent_trace", []) + [
                {"agent": "tool", "output": reply[:80]}
            ]
        }
    except Exception as e:
        logger.error(f"Tool error: {e}")
        return {
            **state,
            "agent_response": f"Tool error: {e}",
            "error"         : str(e)
        }