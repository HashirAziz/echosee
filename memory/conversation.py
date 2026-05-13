# memory/conversation.py — Persistent conversation memory (no deprecated imports)
from langchain_core.messages import HumanMessage, AIMessage
from src.utils.logger import get_logger
import json, os

logger = get_logger("Memory")
MEMORY_FILE = "data/memory_store.json"

class EchoSeeMemory:
    def __init__(self, session_id: str = "default", window: int = 10):
        self.session_id = session_id
        self.window     = window
        self.messages   = []   # list of {role, content}
        self._load()
        logger.info(f"Memory initialized [session={session_id}]")

    def add_interaction(self, human: str, ai: str):
        self.messages.append({"role": "user",      "content": human})
        self.messages.append({"role": "assistant",  "content": ai})
        # Keep only last window*2 messages
        if len(self.messages) > self.window * 2:
            self.messages = self.messages[-(self.window * 2):]
        self._save()

    def get_history(self) -> list:
        return list(self.messages)

    def get_context_string(self) -> str:
        lines = []
        for msg in self.messages:
            prefix = "User" if msg["role"] == "user" else "EchoSee"
            lines.append(f"{prefix}: {msg['content']}")
        return "\n".join(lines)

    def clear(self):
        self.messages = []
        self._save()
        logger.info("Memory cleared.")

    def _save(self):
        os.makedirs("data", exist_ok=True)
        store = {}
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE) as f:
                    store = json.load(f)
            except Exception:
                store = {}
        store[self.session_id] = self.messages
        with open(MEMORY_FILE, "w") as f:
            json.dump(store, f, indent=2)

    def _load(self):
        if not os.path.exists(MEMORY_FILE):
            return
        try:
            with open(MEMORY_FILE) as f:
                store = json.load(f)
            self.messages = store.get(self.session_id, [])
            logger.info(f"Loaded {len(self.messages)} messages from memory.")
        except Exception as e:
            logger.error(f"Memory load error: {e}")
            self.messages = []