# agents/reasoning_agent.py
import config

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import AgentState
from src.utils.logger import get_logger
import os

logger = get_logger("ReasoningAgent")

PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are EchoSee, an intelligent voice AI assistant.
Be concise (max 3 sentences). Responses will be spoken aloud.
No markdown formatting.

Conversation history:
{memory_context}"""),
    ("human", "{user_input}")
])

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7,
                 api_key=os.getenv("OPENAI_API_KEY"))

def reasoning_node(state: AgentState) -> AgentState:
    try:
        chain  = PROMPT | llm
        result = chain.invoke({
            "user_input"    : state.get("user_input", ""),
            "memory_context": state.get("memory_context", "No history yet.")
        })
        reply = result.content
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
        return {**state, "agent_response": "I encountered an error.", "error": str(e)}