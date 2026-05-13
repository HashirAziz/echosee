# graph/router.py — LangGraph conditional router
import config   # loads .env first
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import AgentState
from src.utils.logger import get_logger
import os

logger = get_logger("Router")

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intent classifier for a voice AI system.
Classify the user input into exactly ONE of these intents:
- factual    : user asks a question answerable from documents/knowledge base
- command    : user wants to perform an action (search, open, calculate, etc.)
- sound      : user mentions environmental sounds or asks about sound detection
- general    : general conversation, greetings, small talk

Respond with ONLY the intent word. No explanation."""),
    ("human", "{user_input}")
])

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

def classify_intent(state: AgentState) -> AgentState:
    """LangGraph node: classify user intent → set routing."""
    user_input = state.get("user_input", "")
    if not user_input:
        return {**state, "intent": "general", "next_agent": "reasoning"}

    try:
        chain  = ROUTER_PROMPT | llm
        result = chain.invoke({"user_input": user_input})
        intent = result.content.strip().lower()

        # Validate
        valid  = {"factual", "command", "sound", "general"}
        intent = intent if intent in valid else "general"

        # Map intent → next agent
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
        return {**state, "intent": "general",
                "next_agent": "reasoning", "error": str(e)}


def route_decision(state: AgentState) -> str:
    """LangGraph edge function — returns next node name."""
    return state.get("next_agent", "reasoning")