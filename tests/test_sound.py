# tests/test_sound.py
import sys
sys.path.insert(0, ".")

from src.sound import EchoSee

def on_event(result):
    print(f"\n>>> SOUND EVENT DETECTED <<<")
    print(f"    Type      : {result['event']}")
    print(f"    Direction : {result['direction']} ({result['angle']:.0f}°)")
    print(f"    Confidence: {result['confidence']:.2f}")
    print()

if __name__ == "__main__":
    echosee = EchoSee()
    echosee.run(callback=on_event)