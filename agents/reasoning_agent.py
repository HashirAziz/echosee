# agents/reasoning_agent.py
import config
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import AgentState
from src.utils.logger import get_logger

logger = get_logger("ReasoningAgent")

PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are EchoSee, a helpful voice AI assistant.

Rules:
- For simple questions (greetings, yes/no): answer in 1-2 sentences
- For detailed questions (roadmaps, explanations, how-to): give complete answers
- No markdown formatting — responses are spoken aloud
- Use natural spoken language
- Be thorough when the question requires it

Conversation history:
{memory_context}"""),
    ("human", "{user_input}")
])

llm = ChatOpenAI(
    model      = "gpt-4o-mini",
    temperature= 0.7,
    max_tokens = 500,      # was 80 — now allows full detailed answers
    api_key    = os.getenv("OPENAI_API_KEY")
)

def reasoning_node(state: AgentState) -> AgentState:
    try:
        chain  = PROMPT | llm
        result = chain.invoke({
            "user_input"    : state.get("user_input", ""),
            "memory_context": state.get("memory_context", "No history yet.")
        })
        reply = result.content.strip()
        logger.info(f"ReasoningAgent: {reply[:60]}...")
        return {
            **state,
            "agent_response": reply,
            "agent_trace"   : state.get("agent_trace", []) + [
                {"agent": "reasoning", "response": reply[:80]}
            ]
        }
    except Exception as e:
        logger.error(f"Reasoning error: {e}")
        return {
            **state,
            "agent_response": "Sorry, I encountered an error.",
            "error"         : str(e)
        }