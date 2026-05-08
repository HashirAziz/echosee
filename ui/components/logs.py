# logs.py — System log console panel
import streamlit as st
import time

def render_logs_panel(session):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">📋 System Logs</div>
    """, unsafe_allow_html=True)

    logs = session.get("system_logs", [])

    if not logs:
        st.markdown(
            '<div class="log-console">'
            '<span class="log-info">EchoSee system ready...</span>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        log_html = '<div class="log-console">'
        for entry in logs[-30:]:             # last 30 log lines
            level = entry.get("level", "info")
            msg   = entry.get("msg", "")
            ts    = entry.get("time", "")
            css   = f"log-{level}"
            log_html += (
                f'<div><span class="log-time">[{ts}]</span> '
                f'<span class="{css}">{msg}</span></div>'
            )
        log_html += "</div>"
        st.markdown(log_html, unsafe_allow_html=True)

    # Clear logs button
    if st.button("🗑 Clear Logs", key="clear_logs"):
        session["system_logs"] = []

    st.markdown("</div>", unsafe_allow_html=True)