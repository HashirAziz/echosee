# theme.py — Dark futuristic theme config + CSS injector
import streamlit as st

THEME = {
    "bg_primary"   : "#0D0F14",
    "bg_secondary" : "#13161E",
    "bg_card"      : "#1A1D27",
    "bg_card2"     : "#1E2130",
    "accent_purple": "#7C6BFF",
    "accent_teal"  : "#00D4B4",
    "accent_coral" : "#FF6B6B",
    "accent_amber" : "#FFB347",
    "text_primary" : "#E8EAF0",
    "text_muted"   : "#6B7280",
    "border"       : "#2A2D3E",
    "success"      : "#28C840",
    "warning"      : "#FEBC2E",
    "danger"       : "#FF5F57",
}

def apply_theme():
    """Inject full CSS into Streamlit app."""
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Global ── */
    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        background-color: {THEME['bg_primary']};
        color: {THEME['text_primary']};
    }}
    .stApp {{
        background-color: {THEME['bg_primary']};
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background-color: {THEME['bg_secondary']} !important;
        border-right: 1px solid {THEME['border']};
    }}
    [data-testid="stSidebar"] * {{
        color: {THEME['text_primary']} !important;
    }}

    /* ── Cards ── */
    .echosee-card {{
        background: {THEME['bg_card']};
        border: 1px solid {THEME['border']};
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        transition: border-color 0.2s;
    }}
    .echosee-card:hover {{
        border-color: {THEME['accent_purple']}55;
    }}
    .echosee-card-title {{
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: {THEME['text_muted']};
        margin-bottom: 12px;
    }}

    /* ── Stat cards ── */
    .stat-card {{
        background: {THEME['bg_card2']};
        border: 1px solid {THEME['border']};
        border-radius: 10px;
        padding: 16px 20px;
        text-align: center;
    }}
    .stat-value {{
        font-size: 28px;
        font-weight: 700;
        line-height: 1.1;
        margin: 4px 0;
    }}
    .stat-label {{
        font-size: 11px;
        color: {THEME['text_muted']};
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }}

    /* ── Chat bubbles ── */
    .chat-user {{
        background: linear-gradient(135deg, {THEME['accent_purple']}33, {THEME['accent_purple']}11);
        border: 1px solid {THEME['accent_purple']}44;
        border-radius: 12px 12px 4px 12px;
        padding: 10px 16px;
        margin: 8px 0 8px 60px;
        font-size: 14px;
    }}
    .chat-ai {{
        background: {THEME['bg_card2']};
        border: 1px solid {THEME['border']};
        border-radius: 12px 12px 12px 4px;
        padding: 10px 16px;
        margin: 8px 60px 8px 0;
        font-size: 14px;
    }}
    .chat-label {{
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 0.8px;
        margin-bottom: 4px;
    }}
    .chat-label-user {{ color: {THEME['accent_purple']}; }}
    .chat-label-ai   {{ color: {THEME['accent_teal']}; }}

    /* ── Live transcription ── */
    .live-transcript {{
        background: {THEME['bg_card2']};
        border: 1px solid {THEME['accent_purple']}55;
        border-radius: 8px;
        padding: 10px 16px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 13px;
        color: {THEME['accent_purple']};
        min-height: 44px;
        animation: pulse-border 2s infinite;
    }}
    @keyframes pulse-border {{
        0%, 100% {{ border-color: {THEME['accent_purple']}55; }}
        50%       {{ border-color: {THEME['accent_purple']}CC; }}
    }}

    /* ── Status badges ── */
    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }}
    .badge-active  {{ background: {THEME['success']}22; color: {THEME['success']}; border: 1px solid {THEME['success']}44; }}
    .badge-standby {{ background: {THEME['warning']}22; color: {THEME['warning']}; border: 1px solid {THEME['warning']}44; }}
    .badge-off     {{ background: {THEME['danger']}22;  color: {THEME['danger']};  border: 1px solid {THEME['danger']}44; }}

    /* ── Sound event rows ── */
    .sound-event {{
        background: {THEME['bg_card2']};
        border-left: 3px solid {THEME['accent_teal']};
        border-radius: 0 8px 8px 0;
        padding: 8px 14px;
        margin: 6px 0;
        font-size: 13px;
        display: flex;
        justify-content: space-between;
    }}

    /* ── Lip caption ── */
    .lip-caption {{
        background: linear-gradient(135deg, {THEME['accent_coral']}22, transparent);
        border: 1px solid {THEME['accent_coral']}44;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 15px;
        font-weight: 500;
        text-align: center;
        color: {THEME['accent_coral']};
        min-height: 50px;
    }}

    /* ── Log console ── */
    .log-console {{
        background: #090B0F;
        border: 1px solid {THEME['border']};
        border-radius: 8px;
        padding: 12px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        max-height: 200px;
        overflow-y: auto;
        line-height: 1.7;
    }}
    .log-info  {{ color: {THEME['accent_teal']};   }}
    .log-warn  {{ color: {THEME['accent_amber']};  }}
    .log-error {{ color: {THEME['accent_coral']};  }}
    .log-time  {{ color: {THEME['text_muted']};    }}

    /* ── Buttons ── */
    .stButton > button {{
        background: linear-gradient(135deg, {THEME['accent_purple']}, #5B4FE0);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.2s;
        width: 100%;
    }}
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 4px 20px {THEME['accent_purple']}44;
    }}

    /* ── Header ── */
    .echosee-header {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0 0 20px 0;
        border-bottom: 1px solid {THEME['border']};
        margin-bottom: 20px;
    }}
    .echosee-logo {{
        font-size: 24px;
        font-weight: 800;
        background: linear-gradient(135deg, {THEME['accent_purple']}, {THEME['accent_teal']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}

    /* ── Dividers / misc ── */
    hr {{ border-color: {THEME['border']}; margin: 16px 0; }}
    .stSelectbox > div > div {{
        background: {THEME['bg_card']} !important;
        border-color: {THEME['border']} !important;
        color: {THEME['text_primary']} !important;
    }}
    ::-webkit-scrollbar       {{ width: 4px; }}
    ::-webkit-scrollbar-track {{ background: {THEME['bg_primary']}; }}
    ::-webkit-scrollbar-thumb {{ background: {THEME['border']}; border-radius: 4px; }}
    </style>
    """, unsafe_allow_html=True)