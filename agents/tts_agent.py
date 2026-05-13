# agents/tts_agent.py
from graph.state import AgentState
from src.utils.logger import get_logger
import asyncio, tempfile, edge_tts, os

logger = get_logger("TTSAgent")

async def _synthesize(text: str, voice: str, path: str):
    c = edge_tts.Communicate(text, voice)
    await c.save(path)

def tts_node(state: AgentState) -> AgentState:
    reply = state.get("agent_response", "")
    if not reply:
        return state
    try:
        tmp      = tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False, dir=tempfile.gettempdir()
        )
        tmp_path = tmp.name
        tmp.close()
        voice    = "en-US-JennyNeural"
        asyncio.run(_synthesize(reply, voice, tmp_path))
        logger.info("TTS synthesis complete.")
        return {
            **state,
            "audio_path" : tmp_path,
            "agent_trace": state.get("agent_trace", []) + [
                {"agent": "tts", "audio": tmp_path}
            ]
        }
    except Exception as e:
        logger.error(f"TTS error: {e}")
        return {**state, "error": str(e)}