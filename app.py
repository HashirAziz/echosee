# app.py — EchoSee Streamlit Dashboard (complete, fixed)
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import threading, time, tempfile, os

st.set_page_config(
    page_title="EchoSee AI",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded"
)

from ui.theme                  import apply_theme
from ui.components.chat        import render_chat_panel
from ui.components.sound_panel import render_sound_panel
from ui.components.lip_panel   import render_lip_panel
from ui.components.logs        import render_logs_panel
from ui.components.stats_row   import render_stats_row

apply_theme()

# ── SHARED STATE (thread-safe plain dict) ────────────────────────────
# Background threads ONLY read/write this — NEVER touch st.session_state
if "shared" not in st.session_state:
    st.session_state["shared"] = {
        "mic_running"    : False,
        "chat_history"   : [],
        "live_transcript": "Waiting for speech...",
        "last_audio_path": None,
        "latest_sound"   : {},
        "sound_history"  : [],
        "lip_data"       : {},
        "lip_frame_count": 0,
        "system_logs"    : [],
        "last_latency"   : 0.0,
        "voice_active"   : False,
        "sound_active"   : False,
        "lip_active"     : False,
    }

shared   = st.session_state["shared"]   # shorthand used everywhere
_log_lock = threading.Lock()

# ── UI-only session state ────────────────────────────────────────────
for key, default in {
    "mode"          : "All Systems",
    "whisper_model" : "base.en",
    "tts_voice"     : "en-US-JennyNeural",
    "_voice_thread" : None,
    "_sound_thread" : None,
    "_lip_thread"   : None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Log helper (thread-safe, writes to shared dict) ──────────────────
def log(msg: str, level: str = "info"):
    entry = {"time": time.strftime("%H:%M:%S"), "msg": msg, "level": level}
    with _log_lock:
        shared["system_logs"].append(entry)
        if len(shared["system_logs"]) > 100:
            shared["system_logs"] = shared["system_logs"][-100:]

# ════════════════════════════════════════════════════════════════════
# BACKGROUND WORKERS  (plain dict only — no st.session_state access)
# ════════════════════════════════════════════════════════════════════

def voice_worker(whisper_model: str, tts_voice: str):
    import sys, asyncio, edge_tts
    sys.path.insert(0, ".")

    import config as cfg
    cfg.WHISPER_MODEL = whisper_model
    cfg.TTS_VOICE     = tts_voice

    try:
        from src.voice.stt import SpeechToText
        from src.voice.llm import LLMAgent
    except Exception as e:
        log(f"Voice import error: {e}", "error")
        return

    try:
        stt = SpeechToText()
        llm = LLMAgent()
        shared["voice_active"] = True
        log("Voice pipeline ready", "info")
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
            shared["chat_history"].append({"role": "user", "content": text})
            log(f"STT: {text}", "info")

            # LLM response
            t0    = time.time()
            reply = llm.respond(text)
            shared["last_latency"] = round(time.time() - t0, 2)
            shared["chat_history"].append({"role": "assistant", "content": reply})
            log(f"LLM replied ({shared['last_latency']}s)", "info")

            # TTS — save mp3 for audio widget
            tmp      = tempfile.NamedTemporaryFile(
                suffix=".mp3", delete=False, dir=tempfile.gettempdir()
            )
            tmp_path = tmp.name
            tmp.close()

            async def _tts():
                c = edge_tts.Communicate(reply, tts_voice)
                await c.save(tmp_path)

            asyncio.run(_tts())
            shared["last_audio_path"] = tmp_path
            log("TTS audio ready", "info")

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
            log("Cannot open camera — try index 1", "error")
            shared["lip_data"] = {
                "state"  : "error",
                "caption": "❌ Camera not found",
                "mar"    : 0.0,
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


# ════════════════════════════════════════════════════════════════════
# THREAD STARTERS
# ════════════════════════════════════════════════════════════════════

def start_voice_thread():
    t = st.session_state["_voice_thread"]
    if t is None or not t.is_alive():
        nt = threading.Thread(
            target=voice_worker,
            args=(st.session_state["whisper_model"],
                  st.session_state["tts_voice"]),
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

# ════════════════════════════════════════════════════════════════════
# AUTO-REFRESH
# ════════════════════════════════════════════════════════════════════

if shared["mic_running"]:
    st_autorefresh(interval=2000, key="dashboard_refresh")

# ════════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════════

st.markdown("""
<div class="echosee-header">
    <div class="echosee-logo">⬡ EchoSee</div>
    <div style="color:#6B7280; font-size:13px;">
        AI Voice · Sound Awareness · Lip Reading
    </div>
</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════════

with st.sidebar:
    # Logo
    st.markdown("""
    <div style="text-align:center; padding:16px 0 24px 0;">
        <div style="font-size:26px; font-weight:800;
            background:linear-gradient(135deg,#7C6BFF,#00D4B4);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            background-clip:text;">⬡ EchoSee</div>
        <div style="font-size:11px; color:#6B7280;
                    letter-spacing:2px; margin-top:4px;">
            AI PERCEPTION SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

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

    # Status indicators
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

            # Always start voice
            start_voice_thread()

            # Sound — All Systems or Sound Detection
            if mode in ("All Systems", "Sound Detection"):
                start_sound_thread()

            # Lip — All Systems or Lip Reading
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
    if shared["mic_running"]:
        st.markdown(
            '<div style="text-align:center; margin-top:8px;">'
            '<span class="badge badge-active">● SYSTEM RUNNING</span>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div style="text-align:center; margin-top:8px;">'
            '<span class="badge badge-standby">○ SYSTEM IDLE</span>'
            '</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    # Settings
    st.markdown('<p style="font-size:11px; color:#6B7280; '
                'letter-spacing:1px; margin-bottom:8px;">SETTINGS</p>',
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
        ["en-US-JennyNeural", "en-US-GuyNeural", "en-GB-SoniaNeural"],
        index=["en-US-JennyNeural","en-US-GuyNeural",
               "en-GB-SoniaNeural"].index(st.session_state["tts_voice"]),
        key="sel_tts"
    )

    st.markdown("---")

    # Clear chat
    if st.button("🗑 Clear Conversation", key="btn_clear_chat"):
        shared["chat_history"]    = []
        shared["sound_history"]   = []
        shared["system_logs"]     = []
        shared["lip_frame_count"] = 0
        shared["last_latency"]    = 0.0
        log("Dashboard cleared", "info")

    st.markdown(
        '<div style="text-align:center; font-size:10px; '
        'color:#6B7280; margin-top:12px;">'
        'EchoSee v1.0 · Built with ❤️</div>',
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

mode = st.session_state["mode"]

if mode == "All Systems":
    left, right = st.columns([3, 2])
    with left:
        render_chat_panel(shared)
        render_lip_panel(shared)
    with right:
        render_sound_panel(shared)
        render_logs_panel(shared)

elif mode == "Voice Agent":
    c1, c2 = st.columns([2, 1])
    with c1:
        render_chat_panel(shared)
    with c2:
        render_logs_panel(shared)

elif mode == "Sound Detection":
    c1, c2 = st.columns([2, 1])
    with c1:
        render_sound_panel(shared)
    with c2:
        render_logs_panel(shared)

elif mode == "Lip Reading":
    c1, c2 = st.columns([2, 1])
    with c1:
        render_lip_panel(shared)
    with c2:
        render_logs_panel(shared)