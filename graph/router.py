# graph/router.py
import config
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("Router")

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an intent classifier for a voice AI assistant.
Classify the user input into exactly ONE intent word.

INTENT DEFINITIONS:

general  → Use for:
           - Greetings (hello, hi, how are you)
           - General knowledge questions (what is X, explain X, define X)
           - Concepts, definitions, explanations
           - Opinions, advice, jokes, stories
           - Programming questions, tech explanations
           - Anything an AI can answer from its own knowledge
           EXAMPLES: "what is AI", "explain python", "tell me a joke",
                     "what is machine learning", "how does GPS work",
                     "what is deep learning", "who invented electricity"

command  → Use for:
           - Current news, recent events (after 2023)
           - Real-time data (prices, weather, scores)
           - Web search requests ("search for", "find", "look up")
           - Today's date or time
           - Anything requiring live internet data
           EXAMPLES: "latest AI news", "current bitcoin price",
                     "what happened today", "search for X",
                     "who won yesterday", "weather today"

factual  → Use for:
           - Questions EXPLICITLY about an uploaded PDF or document
           - User says "in the document", "in the PDF", "according to the file"
           - "what does the document say", "summarize the PDF"
           EXAMPLES: "what does the document say about X",
                     "summarize the uploaded PDF",
                     "what is in the file about Y"

sound    → Use for:
           - Questions about environmental sounds or noise
           - Sound detection requests
           EXAMPLES: "what sound do you hear", "detect noise",
                     "what is that sound"

CRITICAL RULES:
- "What is X" or "Explain X" = ALWAYS general (AI knowledge question)
- Only use factual if user EXPLICITLY mentions document/PDF/file
- When unsure between general and factual → choose general
- Respond with ONE word only: general, command, factual, or sound"""),
    ("human", "{user_input}")
])

_llm = None

def _get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model      = "gpt-4o-mini",
            temperature= 0,
            max_tokens = 10,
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

        # Clean up — sometimes model adds punctuation
        intent = intent.split()[0] if intent else "general"
        intent = intent.strip(".,!?")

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