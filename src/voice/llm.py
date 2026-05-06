# llm.py — LLM response via OpenAI
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL
from src.utils.logger import get_logger

logger = get_logger("LLM")

SYSTEM_PROMPT = """You are a helpful, concise voice customer support agent.
Keep responses under 3 sentences. Be friendly and direct.
Never use markdown formatting — responses are spoken aloud."""

class LLMAgent:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        logger.info(f"LLM ready: {OPENAI_MODEL}")

    def respond(self, user_text: str) -> str:
        """Send user message, get assistant reply. Maintains conversation history."""
        self.history.append({"role": "user", "content": user_text})

        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=self.history,
            temperature=0.7,
            max_tokens=150
        )
        reply = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": reply})

        logger.info(f"LLM reply: {reply}")
        return reply

    def reset(self):
        """Clear conversation history (keep system prompt)."""
        self.history = [self.history[0]]
        logger.info("Conversation history cleared.")