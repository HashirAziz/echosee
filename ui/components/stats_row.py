# stats_row.py
import streamlit as st

def render_stats_row(shared: dict):
    c1, c2, c3, c4 = st.columns(4)
    interactions = len(shared.get("chat_history", [])) // 2
    sound_events = len(shared.get("sound_history", []))
    lip_frames   = shared.get("lip_frame_count", 0)
    latency      = shared.get("last_latency", 0.0)

    for col, val, label, color in [
        (c1, str(interactions),  "Interactions", "#7C6BFF"),
        (c2, str(sound_events),  "Sound Events", "#00D4B4"),
        (c3, f"{lip_frames//30}s","Lip Tracked", "#FF6B6B"),
        (c4, f"{latency:.1f}s",  "Last Latency", "#FFB347"),
    ]:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">{label}</div>
                <div class="stat-value" style="color:{color};">{val}</div>
            </div>""", unsafe_allow_html=True)