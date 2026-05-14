# agents/tool_agent.py
import config
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from tools.utility_tools import web_search, get_current_datetime, read_text_file
from tools.sound_tool import detect_sound_event
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("ToolAgent")

_tools = [web_search, get_current_datetime, read_text_file, detect_sound_event]
_llm   = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

_system = SystemMessage(content="""You are a helpful AI assistant with access to tools.
When asked about current events, news, or recent information:
- ALWAYS call web_search first
- Summarize the search results clearly
- Include key facts from the results
- Keep response under 4 sentences for voice output
Never say you cannot find information without trying web_search first.""")

_agent = create_react_agent(_llm, _tools, prompt=_system)

def tool_node(state: AgentState) -> AgentState:
    try:
        result = _agent.invoke({
            "messages": [("human", state.get("user_input", ""))]
        })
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