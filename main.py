# main.py — EchoSee unified entry point
import argparse
from src.orchestrator import Orchestrator

def parse_args():
    parser = argparse.ArgumentParser(
        description="EchoSee — AI Voice + Sound + Lip Reading System"
    )
    parser.add_argument(
        "--mode",
        choices=["voice", "sound", "lip", "all"],
        default="all",
        help=(
            "voice = voice agent only | "
            "sound = sound detection only | "
            "lip   = lip reading only | "
            "all   = full system (default)"
        )
    )
    return parser.parse_args()

if __name__ == "__main__":
    args        = parse_args()
    orchestrator = Orchestrator(mode=args.mode)
    orchestrator.run()