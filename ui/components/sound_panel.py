# sound_panel.py — Sound detection + directional display
import streamlit as st
import plotly.graph_objects as go
import math

def render_sound_panel(session):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">🔊 Sound Detection</div>
    """, unsafe_allow_html=True)

    # Latest event
    latest = session.get("latest_sound", {})
    if latest:
        label      = latest.get("event", "—").upper()
        direction  = latest.get("direction", "—").upper()
        conf       = latest.get("confidence", 0)
        angle      = latest.get("angle", 0)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Event</div>
                <div class="stat-value" style="font-size:18px;
                     color:#00D4B4;">{label}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Direction</div>
                <div class="stat-value" style="font-size:18px;
                     color:#7C6BFF;">{direction}</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Confidence</div>
                <div class="stat-value" style="font-size:18px;
                     color:#FFB347;">{conf:.0%}</div>
            </div>""", unsafe_allow_html=True)

        # Direction radar
        st.markdown("<br>", unsafe_allow_html=True)
        _render_direction_radar(angle)
    else:
        st.markdown(
            '<div style="text-align:center; color:#6B7280; padding:30px;">'
            '🔊 No sound events detected yet</div>',
            unsafe_allow_html=True
        )

    # Event history
    history = session.get("sound_history", [])
    if history:
        st.markdown('<div class="echosee-card-title" '
                    'style="margin-top:12px;">Recent Events</div>',
                    unsafe_allow_html=True)
        for ev in reversed(history[-5:]):
            color_map = {
                "speech": "#00D4B4", "horn": "#FF6B6B",
                "alarm" : "#FF6B6B", "music": "#7C6BFF",
                "knock" : "#FFB347", "unknown": "#6B7280"
            }
            c = color_map.get(ev.get("event", ""), "#6B7280")
            st.markdown(f"""
            <div style="background:#1E2130; border-left:3px solid {c};
                 border-radius:0 8px 8px 0; padding:8px 14px;
                 margin:4px 0; font-size:12px; display:flex;
                 justify-content:space-between;">
                <span style="color:{c}; font-weight:600;">
                    {ev.get('event','—').upper()}
                </span>
                <span style="color:#6B7280;">
                    {ev.get('direction','—')} · {ev.get('confidence',0):.0%}
                </span>
            </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def _render_direction_radar(angle_deg: float):
    """Plotly polar radar showing sound direction."""
    rad = math.radians(angle_deg)

    fig = go.Figure()

    # Background circle
    fig.add_trace(go.Scatterpolar(
        r=[1]*361,
        theta=list(range(361)),
        mode="lines",
        line=dict(color="#2A2D3E", width=1),
        showlegend=False,
        hoverinfo="none"
    ))

    # Direction needle
    fig.add_trace(go.Scatterpolar(
        r=[0, 0.85],
        theta=[0, angle_deg],
        mode="lines+markers",
        line=dict(color="#00D4B4", width=3),
        marker=dict(size=[0, 10], color="#00D4B4"),
        showlegend=False
    ))

    fig.update_layout(
        polar=dict(
            bgcolor="#13161E",
            angularaxis=dict(
                tickvals=[0, 45, 90, 135, 180, 225, 270, 315],
                ticktext=["F", "FR", "R", "BR", "B", "BL", "L", "FL"],
                tickfont=dict(size=10, color="#6B7280"),
                linecolor="#2A2D3E",
                gridcolor="#2A2D3E",
            ),
            radialaxis=dict(visible=False, range=[0, 1]),
        ),
        paper_bgcolor="#0D0F14",
        margin=dict(l=20, r=20, t=20, b=20),
        height=200,
    )
    st.plotly_chart(fig, use_container_width=True)