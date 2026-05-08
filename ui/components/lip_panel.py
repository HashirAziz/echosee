# lip_panel.py — Lip reading caption display
import streamlit as st

def render_lip_panel(session):
    st.markdown("""
    <div class="echosee-card">
        <div class="echosee-card-title">👄 Lip Reading</div>
    """, unsafe_allow_html=True)

    lip_data = session.get("lip_data", {})
    state    = lip_data.get("state",   "—")
    caption  = lip_data.get("caption", "Waiting for camera...")
    mar      = lip_data.get("mar",     0.0)

    # Caption
    st.markdown(
        f'<div class="lip-caption">{caption}</div>',
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # MAR meter
    col1, col2 = st.columns([3, 1])
    with col1:
        mar_pct = min(int((mar / 0.20) * 100), 100)
        st.markdown(f"""
        <div style="margin-top:4px;">
            <div style="font-size:11px; color:#6B7280;
                 margin-bottom:6px;">MOUTH ASPECT RATIO</div>
            <div style="background:#1A1D27; border-radius:4px;
                 height:8px; overflow:hidden;">
                <div style="background:linear-gradient(90deg,#FF6B6B,#FFB347);
                     width:{mar_pct}%; height:100%;
                     border-radius:4px; transition:width 0.3s;">
                </div>
            </div>
            <div style="font-size:11px; color:#6B7280;
                 margin-top:4px;">{mar:.3f} / 0.200</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card" style="margin-top:0;">
            <div class="stat-label">State</div>
            <div style="font-size:12px; font-weight:600;
                 color:#FF6B6B; margin-top:4px;">{state}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)