# chat.py — Conversation chat panel + live transcription
import streamlit as st
import time

def render_chat_panel(session):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">💬 Conversation</div>
    """, unsafe_allow_html=True)

    # Chat history
    chat_container = st.container()
    with chat_container:
        history = session.get("chat_history", [])
        if not history:
            st.markdown(
                '<div style="text-align:center; color:#6B7280; '
                'padding:40px 0; font-size:13px;">'
                '🎙️ Start the microphone to begin a conversation'
                '</div>',
                unsafe_allow_html=True
            )
        for msg in history[-10:]:    # show last 10 messages
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="chat-user">
                    <div class="chat-label chat-label-user">YOU</div>
                    {msg['content']}
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-ai">
                    <div class="chat-label chat-label-ai">⬡ ECHOSEE AI</div>
                    {msg['content']}
                </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Live transcription box
    st.markdown('<div class="echosee-card-title">🎙️ Live Transcription</div>',
                unsafe_allow_html=True)
    live_text = session.get("live_transcript", "Waiting for speech...")
    st.markdown(
        f'<div class="live-transcript">{live_text}</div>',
        unsafe_allow_html=True
    )

    # Audio playback
    st.markdown("<br>", unsafe_allow_html=True)
    audio_path = session.get("last_audio_path")
    if audio_path:
        st.markdown('<div class="echosee-card-title">🔈 Last AI Response</div>',
                    unsafe_allow_html=True)
        try:
            with open(audio_path, "rb") as f:
                st.audio(f.read(), format="audio/mp3")
        except Exception:
            pass