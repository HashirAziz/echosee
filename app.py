# app.py — EchoSee Full LangGraph + Streamlit Dashboard
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import threading, time, tempfile, os

st.set_page_config(
    page_title="EchoSee AI",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded"
)

from ui.theme                    import apply_theme
from ui.components.chat          import render_chat_panel
from ui.components.sound_panel   import render_sound_panel
from ui.components.lip_panel     import render_lip_panel
from ui.components.logs          import render_logs_panel
from ui.components.stats_row     import render_stats_row
from ui.components.agent_panel   import render_agent_panel
from ui.components.trace_panel   import render_trace_panel
from ui.components.memory_panel  import render_memory_panel
from ui.components.rag_panel     import render_rag_panel

apply_theme()

# ── SHARED STATE ─────────────────────────────────────────────────────
if "shared" not in st.session_state:
    st.session_state["shared"] = {
        # System
        "mic_running"        : False,
        "voice_active"       : False,
        "sound_active"       : False,
        "lip_active"         : False,
        # Voice
        "chat_history"       : [],
        "live_transcript"    : "Waiting for speech...",
        "last_audio_path"    : None,
        "last_latency"       : 0.0,
        # Sound
        "latest_sound"       : {},
        "sound_history"      : [],
        # Lip
        "lip_data"           : {},
        "lip_frame_count"    : 0,
        # Logs
        "system_logs"        : [],
        # LangGraph
        "last_trace"         : [],
        "last_intent"        : "",
        "last_active_agent"  : "",
        "last_retrieved_docs": [],
        # Memory
        "memory_history"     : [],
        "session_id"         : "default",
        # RAG
        "rag_docs_count"     : 0,
    }

shared    = st.session_state["shared"]
_log_lock = threading.Lock()

# ── UI session state ──────────────────────────────────────────────────
for key, default in {
    "mode"          : "All Systems",
    "whisper_model" : "base.en",
    "tts_voice"     : "en-US-JennyNeural",
    "ui_tab"        : "Dashboard",
    "_voice_thread" : None,
    "_sound_thread" : None,
    "_lip_thread"   : None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Log helper ────────────────────────────────────────────────────────
def log(msg: str, level: str = "info"):
    with _log_lock:
        shared["system_logs"].append({
            "time" : time.strftime("%H:%M:%S"),
            "msg"  : msg,
            "level": level
        })
        if len(shared["system_logs"]) > 100:
            shared["system_logs"] = shared["system_logs"][-100:]

# ════════════════════════════════════════════════════════════════════
# BACKGROUND WORKERS
# ════════════════════════════════════════════════════════════════════

def voice_worker(whisper_model: str, tts_voice: str, session_id: str):
    import sys
    sys.path.insert(0, ".")
    import config as cfg
    cfg.WHISPER_MODEL = whisper_model
    cfg.TTS_VOICE     = tts_voice

    try:
        from src.voice.stt      import SpeechToText
        from backend.agent_runner import run_agent
    except Exception as e:
        log(f"Voice import error: {e}", "error")
        return

    try:
        stt = SpeechToText()
        shared["voice_active"] = True
        log("Voice + LangGraph pipeline ready", "info")
    except Exception as e:
        log(f"Voice init error: {e}", "error")
        return

    while shared.get("mic_running", False):
        try:
            shared["live_transcript"] = "🎙️ Listening..."
            audio = stt.record_audio()

            if audio is None:
                shared["live_transcript"] = "No speech detected..."
                continue

            shared["live_transcript"] = "⏳ Transcribing..."
            text = stt.transcribe(audio)

            if not text.strip():
                shared["live_transcript"] = "Could not transcribe. Try again."
                continue

            shared["live_transcript"] = f"✅ {text}"
            log(f"STT: {text}", "info")

            # ── Run full LangGraph workflow ──────────────────────────
            shared["live_transcript"] = "🤖 Agents processing..."
            result = run_agent(text, session_id=session_id)

            # Update shared state from result
            reply = result.get("response", "")
            shared["chat_history"].append({"role": "user",      "content": text})
            shared["chat_history"].append({"role": "assistant",  "content": reply})
            shared["last_trace"]         = result.get("trace", [])
            shared["last_intent"]        = result.get("intent", "")
            shared["last_active_agent"]  = result.get("next_agent", "")
            shared["last_latency"]       = result.get("latency", 0.0)
            shared["last_retrieved_docs"]= result.get("retrieved_docs") or []
            shared["last_audio_path"]    = result.get("audio_path")

            # Update memory history for viewer
            from memory.conversation import EchoSeeMemory
            mem = EchoSeeMemory(session_id=session_id)
            shared["memory_history"] = mem.get_history()

            log(f"Agent: {result.get('next_agent')} | "
                f"Intent: {result.get('intent')} | "
                f"{result.get('latency',0):.1f}s", "info")

            if result.get("error"):
                log(f"Agent error: {result['error']}", "error")

        except Exception as e:
            log(f"Voice loop error: {e}", "error")
            time.sleep(1)

    shared["voice_active"] = False
    log("Voice pipeline stopped", "warn")


def sound_worker():
    import sys
    sys.path.insert(0, ".")
    try:
        from src.sound import EchoSee
    except Exception as e:
        log(f"Sound import error: {e}", "error")
        return

    def on_event(result):
        shared["latest_sound"] = result
        shared["sound_history"].append(result)
        shared["sound_active"] = True
        if len(shared["sound_history"]) > 50:
            shared["sound_history"] = shared["sound_history"][-50:]
        log(f"Sound: {result['event']} from {result['direction']}", "info")

    try:
        echosee = EchoSee()
        log("Sound detection started", "info")
        echosee.run(callback=on_event)
    except Exception as e:
        log(f"Sound worker error: {e}", "error")


def lip_worker():
    import sys, cv2
    sys.path.insert(0, ".")
    try:
        from src.lipreading.lip_reader import LipReader
    except Exception as e:
        log(f"Lip import error: {e}", "error")
        return

    try:
        reader = LipReader()
        cap    = cv2.VideoCapture(0)
        if not cap.isOpened():
            log("Cannot open camera", "error")
            shared["lip_data"] = {
                "state": "error", "caption": "❌ Camera not found", "mar": 0.0
            }
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  320)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        shared["lip_active"] = True
        log("Lip reader started", "info")
    except Exception as e:
        log(f"Lip init error: {e}", "error")
        return

    while shared.get("mic_running", False):
        try:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
            result = reader.process_frame(frame)
            shared["lip_data"] = {
                "state"  : result["state"],
                "caption": result["caption"],
                "mar"    : result["mar"],
            }
            shared["lip_frame_count"] = shared.get("lip_frame_count", 0) + 1
        except Exception as e:
            log(f"Lip loop error: {e}", "error")
            time.sleep(0.5)

    cap.release()
    shared["lip_active"] = False
    log("Lip reader stopped", "warn")

# ── Thread starters ───────────────────────────────────────────────────
def start_voice_thread():
    t = st.session_state["_voice_thread"]
    if t is None or not t.is_alive():
        nt = threading.Thread(
            target=voice_worker,
            args=(st.session_state["whisper_model"],
                  st.session_state["tts_voice"],
                  shared["session_id"]),
            daemon=True
        )
        nt.start()
        st.session_state["_voice_thread"] = nt
        log("Voice thread started", "info")

def start_sound_thread():
    t = st.session_state["_sound_thread"]
    if t is None or not t.is_alive():
        nt = threading.Thread(target=sound_worker, daemon=True)
        nt.start()
        st.session_state["_sound_thread"] = nt
        log("Sound thread started", "info")

def start_lip_thread():
    t = st.session_state["_lip_thread"]
    if t is None or not t.is_alive():
        nt = threading.Thread(target=lip_worker, daemon=True)
        nt.start()
        st.session_state["_lip_thread"] = nt
        log("Lip thread started", "info")

# ── Auto-refresh ──────────────────────────────────────────────────────
if shared["mic_running"]:
    st_autorefresh(interval=2000, key="dashboard_refresh")

# ════════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="echosee-header">
    <div class="echosee-logo">⬡ EchoSee</div>
    <div style="color:#6B7280; font-size:13px; margin-left:8px;">
        Multi-Agent AI · LangGraph · Voice · Sound · Vision
    </div>
</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:16px 0 20px 0;">
        <div style="font-size:26px; font-weight:800;
            background:linear-gradient(135deg,#7C6BFF,#00D4B4);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            background-clip:text;">⬡ EchoSee</div>
        <div style="font-size:10px; color:#6B7280;
                    letter-spacing:2px; margin-top:4px;">
            MULTI-AGENT AI PLATFORM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # View selector
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">VIEW</p>',
                unsafe_allow_html=True)
    st.session_state["ui_tab"] = st.selectbox(
        "view",
        ["Dashboard", "Agent Workflow", "Memory & RAG", "Sound & Lip"],
        index=["Dashboard","Agent Workflow",
               "Memory & RAG","Sound & Lip"].index(
                   st.session_state["ui_tab"]),
        label_visibility="collapsed",
        key="view_select"
    )

    st.markdown("---")

    # Mode selector
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">MODE</p>',
                unsafe_allow_html=True)
    st.session_state["mode"] = st.selectbox(
        "mode",
        ["All Systems", "Voice Agent", "Sound Detection", "Lip Reading"],
        index=["All Systems","Voice Agent",
               "Sound Detection","Lip Reading"].index(
                   st.session_state["mode"]),
        label_visibility="collapsed",
        key="mode_select"
    )

    st.markdown("---")

    # Status
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">STATUS</p>',
                unsafe_allow_html=True)
    for label, active in [
        ("🎙️ Voice",    shared["voice_active"]),
        ("🔊 Sound",    shared["sound_active"]),
        ("👄 Lip Read", shared["lip_active"]),
    ]:
        badge = "active" if active else "standby"
        text  = "● ACTIVE" if active else "○ STANDBY"
        st.markdown(
            f'<div style="display:flex; justify-content:space-between;'
            f'align-items:center; margin:6px 0;">'
            f'<span style="font-size:13px;">{label}</span>'
            f'<span class="badge badge-{badge}">{text}</span></div>',
            unsafe_allow_html=True
        )

    # Last intent indicator
    intent = shared.get("last_intent", "")
    if intent:
        colors = {"general":"#7C6BFF","factual":"#00D4B4",
                  "command":"#FFB347","sound":"#FF6B6B"}
        c = colors.get(intent, "#6B7280")
        st.markdown(
            f'<div style="text-align:center; margin-top:8px;">'
            f'<span style="background:{c}22; color:{c}; '
            f'border:1px solid {c}44; padding:3px 12px; '
            f'border-radius:10px; font-size:11px;">🔀 {intent.upper()}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    # Mic controls
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">MIC CONTROL</p>',
                unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶ Start", key="btn_start"):
            shared["mic_running"] = True
            mode = st.session_state["mode"]
            start_voice_thread()
            if mode in ("All Systems", "Sound Detection"):
                start_sound_thread()
            if mode in ("All Systems", "Lip Reading"):
                start_lip_thread()

    with col2:
        if st.button("⏹ Stop", key="btn_stop"):
            shared["mic_running"]     = False
            shared["voice_active"]    = False
            shared["sound_active"]    = False
            shared["lip_active"]      = False
            shared["live_transcript"] = "⏹ Stopped."
            log("All modules stopped", "warn")

    # Running indicator
    status_badge = "active" if shared["mic_running"] else "standby"
    status_text  = "● SYSTEM RUNNING" if shared["mic_running"] else "○ SYSTEM IDLE"
    st.markdown(
        f'<div style="text-align:center; margin-top:8px;">'
        f'<span class="badge badge-{status_badge}">{status_text}</span>'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Settings
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">SETTINGS</p>',
                unsafe_allow_html=True)
    st.session_state["whisper_model"] = st.selectbox(
        "Whisper Model", ["base.en", "small", "medium"],
        index=["base.en","small","medium"].index(
            st.session_state["whisper_model"]),
        key="sel_whisper"
    )
    st.session_state["tts_voice"] = st.selectbox(
        "TTS Voice",
        ["en-US-JennyNeural","en-US-GuyNeural","en-GB-SoniaNeural"],
        index=["en-US-JennyNeural","en-US-GuyNeural",
               "en-GB-SoniaNeural"].index(st.session_state["tts_voice"]),
        key="sel_tts"
    )

    # Session ID
    shared["session_id"] = st.text_input(
        "Session ID", value=shared.get("session_id","default"),
        key="session_input"
    )

    st.markdown("---")

    # Clear all
    if st.button("🗑 Clear All", key="btn_clear_all"):
        shared["chat_history"]        = []
        shared["sound_history"]       = []
        shared["system_logs"]         = []
        shared["lip_frame_count"]     = 0
        shared["last_latency"]        = 0.0
        shared["last_trace"]          = []
        shared["last_intent"]         = ""
        shared["memory_history"]      = []
        shared["last_retrieved_docs"] = []
        log("Dashboard cleared", "info")

    st.markdown(
        '<div style="text-align:center; font-size:10px; '
        'color:#6B7280; margin-top:12px;">'
        'EchoSee v2.0 · LangGraph + LangChain</div>',
        unsafe_allow_html=True
    )

# ════════════════════════════════════════════════════════════════════
# STATS ROW
# ════════════════════════════════════════════════════════════════════
render_stats_row(shared)
st.markdown("<br>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════
# MAIN LAYOUT — VIEW TABS
# ════════════════════════════════════════════════════════════════════
view = st.session_state["ui_tab"]

if view == "Dashboard":
    left, right = st.columns([3, 2])
    with left:
        render_chat_panel(shared)
    with right:
        render_agent_panel(shared)
        render_logs_panel(shared)

elif view == "Agent Workflow":
    left, right = st.columns([3, 2])
    with left:
        render_trace_panel(shared)
        render_agent_panel(shared)
    with right:
        render_logs_panel(shared)

elif view == "Memory & RAG":
    left, right = st.columns([1, 1])
    with left:
        render_memory_panel(shared)
    with right:
        render_rag_panel(shared)

elif view == "Sound & Lip":
    left, right = st.columns([1, 1])
    with left:
        render_sound_panel(shared)
    with right:
        render_lip_panel(shared)