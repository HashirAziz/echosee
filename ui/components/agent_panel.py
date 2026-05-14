# agent_panel.py — Shows which agent is active + workflow status
import streamlit as st

AGENT_META = {
    "speech"   : {"icon": "🎙️", "color": "#7C6BFF", "label": "Speech Agent"},
    "router"   : {"icon": "🔀", "color": "#FFB347", "label": "LangGraph Router"},
    "reasoning": {"icon": "🧠", "color": "#00D4B4", "label": "Reasoning Agent"},
    "rag"      : {"icon": "📚", "color": "#00D4B4", "label": "RAG Agent"},
    "tool"     : {"icon": "🔧", "color": "#FF6B6B", "label": "Tool Agent"},
    "sound"    : {"icon": "🔊", "color": "#FF6B6B", "label": "Sound Agent"},
    "memory"   : {"icon": "💾", "color": "#7C6BFF", "label": "Memory Agent"},
    "tts"      : {"icon": "🔈", "color": "#FFB347", "label": "TTS Agent"},
}

def render_agent_panel(shared: dict):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">⚡ Agent Activity</div>
    """, unsafe_allow_html=True)

    trace      = shared.get("last_trace", [])
    last_agent = shared.get("last_active_agent", "")

    if not trace:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:20px;">'
            'No agent activity yet. Start a conversation.</div>',
            unsafe_allow_html=True
        )
    else:
        # Show all agents in pipeline order
        pipeline = ["speech","router","reasoning","rag",
                    "tool","sound","memory","tts"]
        fired    = {t["agent"] for t in trace}

        for agent_key in pipeline:
            meta    = AGENT_META.get(agent_key, {})
            icon    = meta.get("icon",  "●")
            color   = meta.get("color", "#6B7280")
            label   = meta.get("label", agent_key)
            active  = agent_key in fired
            is_last = agent_key == last_agent

            if active:
                border = f"border-left: 3px solid {color};"
                opacity = "1.0"
                badge = f'<span style="background:{color}22; color:{color}; border:1px solid {color}44; padding:2px 8px; border-radius:10px; font-size:10px; font-weight:600;">FIRED</span>'
            else:
                border  = "border-left: 3px solid #2A2D3E;"
                opacity = "0.35"
                badge   = ""

            st.markdown(f"""
            <div style="display:flex; align-items:center;
                 justify-content:space-between;
                 background:#1A1D27; {border}
                 border-radius:0 8px 8px 0;
                 padding:8px 14px; margin:5px 0;
                 opacity:{opacity}; transition:all 0.3s;">
                <span style="font-size:13px;">
                    {icon} <strong>{label}</strong>
                </span>
                {badge}
            </div>""", unsafe_allow_html=True)

    # Intent badge
    intent = shared.get("last_intent", "")
    if intent:
        intent_colors = {
            "general" : "#7C6BFF",
            "factual" : "#00D4B4",
            "command" : "#FFB347",
            "sound"   : "#FF6B6B",
        }
        c = intent_colors.get(intent, "#6B7280")
        st.markdown(f"""
        <div style="margin-top:12px; text-align:center;">
            <span style="font-size:11px; color:#6B7280;">LAST INTENT</span><br>
            <span style="background:{c}22; color:{c};
                 border:1px solid {c}44; padding:4px 16px;
                 border-radius:12px; font-size:13px;
                 font-weight:600;">{intent.upper()}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)