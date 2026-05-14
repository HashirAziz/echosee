# trace_panel.py — Shows full LangGraph decision trace
import streamlit as st
import json

AGENT_ICONS = {
    "speech"   : "🎙️",
    "router"   : "🔀",
    "reasoning": "🧠",
    "rag"      : "📚",
    "tool"     : "🔧",
    "sound"    : "🔊",
    "memory"   : "💾",
    "tts"      : "🔈",
    "system"   : "⚙️",
}

def render_trace_panel(shared: dict):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">🔍 AI Decision Trace</div>
    """, unsafe_allow_html=True)

    trace   = shared.get("last_trace", [])
    latency = shared.get("last_latency", 0.0)

    if not trace:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:20px;">'
            'Trace will appear after first interaction.</div>',
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # Latency bar
    st.markdown(f"""
    <div style="display:flex; justify-content:space-between;
         align-items:center; margin-bottom:12px;">
        <span style="font-size:11px; color:#6B7280;">
            {len(trace)} steps · {latency:.2f}s total
        </span>
        <span style="background:#00D4B422; color:#00D4B4;
             border:1px solid #00D4B444; padding:2px 10px;
             border-radius:10px; font-size:11px;">
            ✓ COMPLETE
        </span>
    </div>""", unsafe_allow_html=True)

    # Deduplicate trace by agent (keep last occurrence)
    seen    = {}
    for step in trace:
        seen[step["agent"]] = step
    unique_trace = list(seen.values())

    # Render each step
    for i, step in enumerate(unique_trace):
        agent  = step.get("agent", "unknown")
        icon   = AGENT_ICONS.get(agent, "●")
        detail = {k: v for k, v in step.items() if k != "agent"}

        # Format detail
        detail_str = ""
        for k, v in detail.items():
            val = str(v)[:80] + "..." if len(str(v)) > 80 else str(v)
            detail_str += f'<span style="color:#6B7280;">{k}:</span> {val}  '

        connector = (
            '<div style="width:1px; height:8px; background:#2A2D3E; '
            'margin-left:18px;"></div>'
            if i < len(unique_trace) - 1 else ""
        )

        st.markdown(f"""
        <div style="display:flex; align-items:flex-start; gap:10px;">
            <div style="background:#1E2130; border-radius:50%;
                 width:28px; height:28px; display:flex;
                 align-items:center; justify-content:center;
                 font-size:13px; flex-shrink:0;">{icon}</div>
            <div style="background:#1A1D27; border-radius:8px;
                 padding:8px 12px; flex:1; margin-bottom:4px;">
                <div style="font-size:12px; font-weight:600;
                     color:#E8EAF0; margin-bottom:3px;">
                    {agent.upper()}
                </div>
                <div style="font-size:11px; color:#6B7280;
                     font-family:'JetBrains Mono',monospace;">
                    {detail_str}
                </div>
            </div>
        </div>
        {connector}
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)