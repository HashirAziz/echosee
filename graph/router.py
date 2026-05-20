# graph/router.py
import config
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("Router")

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intent classifier. Reply with ONE word only.

Intents:
- general  : greetings, opinions, conversation, jokes
- command  : web search, current news, today's info, calculations, dates
- factual  : questions about uploaded PDF documents only
- sound    : questions about environmental sounds or audio detection

IMPORTANT: news, current events, prices, weather = command
Uploaded docs, PDF content = factual

One word response only."""),
    ("human", "{user_input}")
])

# Module-level LLM — instantiated once, reused
_llm = None

def _get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model      = "gpt-4o-mini",
            temperature= 0,
            max_tokens = 10,           # only needs 1 word — super fast
            api_key    = os.getenv("OPENAI_API_KEY")
        )
    return _llm

def classify_intent(state: AgentState) -> AgentState:
    user_input = state.get("user_input", "")
    if not user_input:
        return {**state, "intent": "general", "next_agent": "reasoning"}

    try:
        chain  = ROUTER_PROMPT | _get_llm()
        result = chain.invoke({"user_input": user_input})
        intent = result.content.strip().lower()

        valid     = {"factual", "command", "sound", "general"}
        intent    = intent if intent in valid else "general"
        route_map = {
            "factual" : "rag",
            "command" : "tool",
            "sound"   : "sound",
            "general" : "reasoning",
        }
        next_agent = route_map[intent]
        logger.info(f"Intent: {intent} → {next_agent}")

        return {
            **state,
            "intent"     : intent,
            "next_agent" : next_agent,
            "agent_trace": state.get("agent_trace", []) + [
                {"agent": "router", "intent": intent, "next": next_agent}
            ]
        }
    except Exception as e:
        logger.error(f"Router error: {e}")
        return {
            **state,
            "intent"    : "general",
            "next_agent": "reasoning",
            "error"     : str(e)
        }

def route_decision(state: AgentState) -> str:
    return state.get("next_agent", "reasoning")