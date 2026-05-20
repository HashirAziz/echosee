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
        "mic_running"        : False,
        "voice_active"       : False,
        "sound_active"       : False,
        "lip_active"         : False,
        "chat_history"       : [],
        "live_transcript"    : "Waiting for speech...",
        "last_audio_path"    : None,
        "last_latency"       : 0.0,
        "latest_sound"       : {},
        "sound_history"      : [],
        "lip_data"           : {},
        "lip_frame_count"    : 0,
        "system_logs"        : [],
        "last_trace"         : [],
        "last_intent"        : "",
        "last_active_agent"  : "",
        "last_retrieved_docs": [],
        "memory_history"     : [],
        "session_id"         : "default",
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
        import asyncio
        import edge_tts
        import soundfile   as sf
        import sounddevice as sd
        from src.voice.stt        import SpeechToText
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
            # Step 1 — Listen
            shared["live_transcript"] = "🎙️ Listening..."
            audio = stt.record_audio()

            if audio is None:
                shared["live_transcript"] = "No speech detected..."
                continue

            # Step 2 — Transcribe
            shared["live_transcript"] = "⏳ Transcribing..."
            text = stt.transcribe(audio)

            if not text.strip():
                shared["live_transcript"] = "Could not transcribe. Try again."
                continue

            shared["live_transcript"] = f"✅ {text}"
            log(f"STT: {text}", "info")

            # Step 3 — Run LangGraph agents
            shared["live_transcript"] = "🤖 Agents processing..."
            result = run_agent(text, session_id=session_id)
            reply  = result.get("response", "")

            # Step 4 — Update UI state
            shared["chat_history"].append({"role": "user",      "content": text})
            shared["chat_history"].append({"role": "assistant",  "content": reply})
            shared["last_trace"]          = result.get("trace", [])
            shared["last_intent"]         = result.get("intent", "")
            shared["last_active_agent"]   = result.get("next_agent", "")
            shared["last_latency"]        = result.get("latency", 0.0)
            shared["last_retrieved_docs"] = result.get("retrieved_docs") or []

            log(f"Agent: {result.get('next_agent')} | "
                f"Intent: {result.get('intent')} | "
                f"{result.get('latency', 0):.1f}s", "info")

            # Step 5 — Update memory viewer
            try:
                from memory.conversation import EchoSeeMemory
                mem = EchoSeeMemory(session_id=session_id)
                shared["memory_history"] = mem.get_history()
            except Exception as e:
                log(f"Memory update error: {e}", "warn")

            # Step 6 — TTS synthesize + AUTO-PLAY (fixed asyncio + stutter-free)
            if reply.strip():
                mp3_path = None
                wav_path = None
                try:
                    mp3_tmp = tempfile.NamedTemporaryFile(
                        suffix=".mp3", delete=False,
                        dir=tempfile.gettempdir()
                    )
                    mp3_path = mp3_tmp.name
                    mp3_tmp.close()

                    wav_tmp = tempfile.NamedTemporaryFile(
                        suffix=".wav", delete=False,
                        dir=tempfile.gettempdir()
                    )
                    wav_path = wav_tmp.name
                    wav_tmp.close()

                    # Use new event loop per call — fixes thread shutdown error
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        async def _synthesize():
                            c = edge_tts.Communicate(reply, tts_voice)
                            await c.save(mp3_path)
                        loop.run_until_complete(_synthesize())
                    finally:
                        loop.close()

                    # Save MP3 path for UI audio widget
                    shared["last_audio_path"] = mp3_path

                    # Convert MP3 → WAV for stutter-free playback
                    try:
                        from pydub import AudioSegment
                        sound = AudioSegment.from_mp3(mp3_path)
                        sound = sound.set_frame_rate(22050)
                        sound.export(wav_path, format="wav")
                        data, sr = sf.read(wav_path)
                        log("TTS converted to WAV — playing...", "info")
                    except Exception:
                        # Fallback: read MP3 directly
                        data, sr = sf.read(mp3_path)
                        log("TTS playing MP3 directly...", "info")

                    # Play with larger blocksize — no stutter
                    sd.play(data, sr, blocksize=4096)
                    sd.wait()
                    log("TTS playback complete.", "info")

                except Exception as e:
                    log(f"TTS error: {e}", "error")
                finally:
                    # Cleanup WAV only — keep MP3 for UI widget
                    try:
                        if wav_path and os.path.exists(wav_path):
                            os.unlink(wav_path)
                    except Exception:
                        pass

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

        # Try CAP_DSHOW first (faster on Windows), fallback to index 1
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap = cv2.VideoCapture(0)   # last resort default
        if not cap.isOpened():
            log("Cannot open camera — lip reading disabled", "error")
            shared["lip_data"] = {
                "state"  : "error",
                "caption": "❌ Camera not found",
                "mar"    : 0.0
            }
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  320)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        cap.set(cv2.CAP_PROP_FPS, 15)      # lower FPS = less CPU
        shared["lip_active"] = True
        log("Lip reader started", "info")

    except Exception as e:
        log(f"Lip init error: {e}", "error")
        return

    fail_count = 0
    while shared.get("mic_running", False):
        try:
            ret, frame = cap.read()
            if not ret:
                fail_count += 1
                if fail_count > 30:
                    log("Camera feed lost — stopping lip reader", "error")
                    break
                time.sleep(0.1)
                continue

            fail_count = 0
            result = reader.process_frame(frame)
            shared["lip_data"] = {
                "state"  : result["state"],
                "caption": result["caption"],
                "mar"    : result["mar"],
            }
            shared["lip_frame_count"] = shared.get("lip_frame_count", 0) + 1
            time.sleep(0.05)    # ~20 fps max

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
            args=(
                st.session_state["whisper_model"],
                st.session_state["tts_voice"],
                shared["session_id"],
            ),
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
    <div style="color:#7C6B9E; font-size:15px; margin-left:4px;">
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
        <div style="font-size:28px; font-weight:900;
            background: linear-gradient(135deg,
                #C084FC 0%, #9B6DFF 30%, #FF6EC7 65%, #C084FC 100%);
            background-size: 200% auto;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            filter: drop-shadow(0 0 20px rgba(155,109,255,0.5));">
            ⬡ EchoSee
        </div>
        <div style="font-size:11px; color:#7C6B9E;
                    letter-spacing:2.5px; margin-top:6px;
                    text-transform:uppercase;">
            Multi-Agent AI Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # View selector
    st.markdown('<p style="font-size:12px; color:#7C6B9E; '
                'letter-spacing:1.5px; margin-bottom:8px; '
                'text-transform:uppercase;">View</p>',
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
    st.markdown('<p style="font-size:12px; color:#7C6B9E; '
                'letter-spacing:1.5px; margin-bottom:8px; '
                'text-transform:uppercase;">Mode</p>',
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

    # Status indicators
    st.markdown('<p style="font-size:12px; color:#7C6B9E; '
                'letter-spacing:1.5px; margin-bottom:8px; '
                'text-transform:uppercase;">Status</p>',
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
            f'align-items:center; margin:8px 0;">'
            f'<span style="font-size:14px;">{label}</span>'
            f'<span class="badge badge-{badge}">{text}</span></div>',
            unsafe_allow_html=True
        )

    # Intent indicator
    intent = shared.get("last_intent", "")
    if intent:
        colors = {
            "general" : "#9B6DFF",
            "factual" : "#C084FC",
            "command" : "#FBBF24",
            "sound"   : "#FF6EC7"
        }
        c = colors.get(intent, "#7C6B9E")
        st.markdown(
            f'<div style="text-align:center; margin-top:10px;">'
            f'<span style="background:{c}22; color:{c}; '
            f'border:1px solid {c}44; padding:4px 14px; '
            f'border-radius:12px; font-size:12px; font-weight:700;">'
            f'🔀 {intent.upper()}</span></div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    # Mic controls
    st.markdown('<p style="font-size:12px; color:#7C6B9E; '
                'letter-spacing:1.5px; margin-bottom:8px; '
                'text-transform:uppercase;">Mic Control</p>',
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
            try:
                import sounddevice as sd
                sd.stop()
            except Exception:
                pass
            log("All modules stopped", "warn")

    # Running indicator
    status_badge = "active" if shared["mic_running"] else "standby"
    status_text  = "● SYSTEM RUNNING" if shared["mic_running"] else "○ SYSTEM IDLE"
    st.markdown(
        f'<div style="text-align:center; margin-top:10px;">'
        f'<span class="badge badge-{status_badge}">{status_text}</span>'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Settings
    st.markdown('<p style="font-size:12px; color:#7C6B9E; '
                'letter-spacing:1.5px; margin-bottom:8px; '
                'text-transform:uppercase;">Settings</p>',
                unsafe_allow_html=True)
    st.session_state["whisper_model"] = st.selectbox(
        "Whisper Model",
        ["base.en", "small", "medium"],
        index=["base.en","small","medium"].index(
            st.session_state["whisper_model"]),
        key="sel_whisper"
    )
    st.session_state["tts_voice"] = st.selectbox(
        "TTS Voice",
        ["en-US-JennyNeural","en-US-GuyNeural","en-GB-SoniaNeural"],
        index=["en-US-JennyNeural","en-US-GuyNeural",
               "en-GB-SoniaNeural"].index(
                   st.session_state["tts_voice"]),
        key="sel_tts"
    )
    shared["session_id"] = st.text_input(
        "Session ID",
        value=shared.get("session_id", "default"),
        key="session_input"
    )

    st.markdown("---")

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
        '<div style="text-align:center; font-size:12px; '
        'color:#7C6B9E; margin-top:14px;">'
        'EchoSee v2.0 · LangGraph + LangChain</div>',
        unsafe_allow_html=True
    )

# ════════════════════════════════════════════════════════════════════
# STATS ROW
# ════════════════════════════════════════════════════════════════════
render_stats_row(shared)
st.markdown("<br>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════
# MAIN LAYOUT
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