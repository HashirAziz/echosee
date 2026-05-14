# memory_panel.py — Shows persistent LangChain memory
import streamlit as st

def render_memory_panel(shared: dict):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">💾 Conversation Memory</div>
    """, unsafe_allow_html=True)

    history = shared.get("memory_history", [])

    if not history:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:20px;">'
            'Memory is empty. Start talking to build context.</div>',
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # Memory stats
    user_msgs = sum(1 for m in history if m["role"] == "user")
    st.markdown(f"""
    <div style="display:flex; gap:12px; margin-bottom:12px;">
        <div style="background:#1E2130; border-radius:8px;
             padding:8px 14px; flex:1; text-align:center;">
            <div style="font-size:18px; font-weight:700;
                 color:#7C6BFF;">{user_msgs}</div>
            <div style="font-size:10px; color:#6B7280;">EXCHANGES</div>
        </div>
        <div style="background:#1E2130; border-radius:8px;
             padding:8px 14px; flex:1; text-align:center;">
            <div style="font-size:18px; font-weight:700;
                 color:#00D4B4;">{len(history)}</div>
            <div style="font-size:10px; color:#6B7280;">MESSAGES</div>
        </div>
    </div>""", unsafe_allow_html=True)

    # Scrollable memory log
    html = '<div style="max-height:280px; overflow-y:auto;">'
    for msg in history[-14:]:
        role    = msg["role"]
        content = msg["content"][:120] + "..." \
                  if len(msg["content"]) > 120 else msg["content"]

        if role == "user":
            icon  = "👤"
            color = "#7C6BFF"
            label = "YOU"
        else:
            icon  = "⬡"
            color = "#00D4B4"
            label = "ECHOSEE"

        html += f"""
        <div style="display:flex; gap:8px; margin:6px 0;
             align-items:flex-start;">
            <span style="font-size:14px;">{icon}</span>
            <div style="background:#1E2130; border-radius:8px;
                 padding:7px 12px; flex:1;">
                <div style="font-size:10px; font-weight:600;
                     color:{color}; margin-bottom:3px;">{label}</div>
                <div style="font-size:12px; color:#C0C4CC;">
                    {content}
                </div>
            </div>
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    # Clear memory button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑 Clear Memory", key="btn_clear_memory"):
        shared["memory_history"] = []
        from memory.conversation import EchoSeeMemory
        EchoSeeMemory(session_id=shared.get("session_id","default")).clear()
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)