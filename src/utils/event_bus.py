# event_bus.py — Shared event bus for cross-module communication
import threading
from collections import defaultdict
from src.utils.logger import get_logger

logger = get_logger("EventBus")

class EventBus:
    """
    Simple pub/sub event bus.
    Modules publish events; other modules subscribe to them.
    """
    _instance = None
    _lock     = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._subscribers = defaultdict(list)
                cls._instance._history     = []
        return cls._instance

    def subscribe(self, event_type: str, callback):
        """Register a callback for an event type."""
        self._subscribers[event_type].append(callback)

    def publish(self, event_type: str, data: dict):
        """Fire an event to all subscribers."""
        payload = {"type": event_type, **data}
        self._history.append(payload)
        for cb in self._subscribers.get(event_type, []):
            try:
                cb(payload)
            except Exception as e:
                logger.error(f"EventBus callback error [{event_type}]: {e}")

    def get_history(self, event_type: str = None) -> list:
        if event_type:
            return [e for e in self._history if e["type"] == event_type]
        return list(self._history)

# Singleton instance — import this everywhere
bus = EventBus()