# sidebar.py — Sidebar navigation + controls
import streamlit as st
from ui.theme import THEME

def render_sidebar(session):
    with st.sidebar:
        # Logo
        st.markdown("""
        <div style="text-align:center; padding: 16px 0 24px 0;">
            <div style="font-size:28px; font-weight:800;
                background: linear-gradient(135deg, #7C6BFF, #00D4B4);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;">
                ⬡ EchoSee
            </div>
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

        mode = st.selectbox(
            label="mode",
            options=["All Systems", "Voice Agent", "Sound Detection", "Lip Reading"],
            index=0,
            label_visibility="collapsed"
        )
        session["mode"] = mode

        st.markdown("---")

        # Module status
        st.markdown('<p style="font-size:11px; color:#6B7280; '
                    'letter-spacing:1px; margin-bottom:8px;">STATUS</p>',
                    unsafe_allow_html=True)

        statuses = {
            "🎙️ Voice"  : session.get("voice_active", False),
            "🔊 Sound"  : session.get("sound_active", False),
            "👄 Lip Read": session.get("lip_active", False),
        }
        for label, active in statuses.items():
            badge = ("active" if active else "standby")
            badge_text = ("● ACTIVE" if active else "○ STANDBY")
            st.markdown(
                f'<div style="display:flex; justify-content:space-between; '
                f'align-items:center; margin:6px 0;">'
                f'<span style="font-size:13px;">{label}</span>'
                f'<span class="badge badge-{badge}">{badge_text}</span>'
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
            if st.button("▶ Start", key="start_mic"):
                session["mic_running"] = True
                session["voice_active"] = True
        with col2:
            if st.button("⏹ Stop", key="stop_mic"):
                session["mic_running"] = False
                session["voice_active"] = False

        st.markdown("---")

        # Settings
        st.markdown('<p style="font-size:11px; color:#6B7280; '
                    'letter-spacing:1px; margin-bottom:8px;">SETTINGS</p>',
                    unsafe_allow_html=True)

        session["whisper_model"] = st.selectbox(
            "Whisper Model",
            ["base.en", "small", "medium"],
            index=0
        )
        session["tts_voice"] = st.selectbox(
            "TTS Voice",
            ["en-US-JennyNeural", "en-US-GuyNeural", "en-GB-SoniaNeural"],
            index=0
        )
        session["chunk_duration"] = st.slider(
            "Silence timeout (s)", 1.0, 4.0, 1.5, 0.5
        )

        st.markdown("---")
        st.markdown(
            '<div style="text-align:center; font-size:10px; color:#6B7280;">'
            'EchoSee v1.0 · Built with ❤️</div>',
            unsafe_allow_html=True
        )

    return session