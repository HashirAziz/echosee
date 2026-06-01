# test_routing.py
from backend.agent_runner import run_agent

tests = [
    "What is artificial intelligence?",
    "What is machine learning?",
    "Explain deep learning",
    "What is Python programming?",
    "What does the document say about git?",
    "Latest AI news today",
    "What sound do you hear",
]

print("="*60)
for q in tests:
    r = run_agent(q)
    intent    = r["intent"]
    agent     = r["next_agent"]
    reply     = r["response"][:80]
    status    = "✅" if intent in ["general","command","factual","sound"] else "❌"
    print(f"{status} Q: {q}")
    print(f"   Intent : {intent}")
    print(f"   Agent  : {agent}")
    print(f"   Reply  : {reply}")
    print()