# ui/theme.py — Purple Galaxy + Glassmorphism Theme (Full)
import streamlit as st

THEME = {
    "bg_primary"   : "#0A0A0F",
    "bg_secondary" : "#0F0F1A",
    "bg_card"      : "rgba(255,255,255,0.04)",
    "accent_purple": "#9B6DFF",
    "accent_pink"  : "#FF6EC7",
    "accent_violet": "#C084FC",
    "accent_cyan"  : "#67E8F9",
    "text_primary" : "#F0E6FF",
    "text_muted"   : "#7C6B9E",
    "border"       : "rgba(155,109,255,0.15)",
    "success"      : "#4ADE80",
    "warning"      : "#FBBF24",
    "danger"       : "#F87171",
}

def apply_theme():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Global ── */
    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        background-color: {THEME['bg_primary']};
        color: {THEME['text_primary']};
        font-size: 15px;
    }}

    /* ── Animated galaxy background ── */
    .stApp {{
        background:
            radial-gradient(ellipse at 20% 50%,
                rgba(155,109,255,0.10) 0%, transparent 60%),
            radial-gradient(ellipse at 80% 20%,
                rgba(255,110,199,0.08) 0%, transparent 55%),
            radial-gradient(ellipse at 60% 80%,
                rgba(192,132,252,0.06) 0%, transparent 50%),
            radial-gradient(ellipse at 10% 90%,
                rgba(103,232,249,0.04) 0%, transparent 45%),
            {THEME['bg_primary']};
        background-attachment: fixed;
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg,
            rgba(18,10,40,0.97) 0%,
            rgba(10,8,28,0.99) 100%) !important;
        border-right: 1px solid rgba(155,109,255,0.18) !important;
        backdrop-filter: blur(24px);
    }}
    [data-testid="stSidebar"] * {{
        color: {THEME['text_primary']} !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div {{
        font-size: 14px !important;
    }}
    [data-testid="stSidebar"] label {{
        font-size: 13px !important;
        color: {THEME['text_muted']} !important;
    }}

    /* ── Glassmorphism cards ── */
    .echosee-card {{
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(155,109,255,0.22);
        border-radius: 18px;
        padding: 22px;
        margin-bottom: 18px;
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
        box-shadow:
            0 4px 24px rgba(155,109,255,0.10),
            0 1px 0 rgba(255,255,255,0.06) inset;
        transition: border-color 0.3s, box-shadow 0.3s;
        position: relative;
        overflow: hidden;
    }}
    .echosee-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: linear-gradient(90deg,
            transparent 0%,
            rgba(155,109,255,0.50) 30%,
            rgba(255,110,199,0.40) 70%,
            transparent 100%);
    }}
    .echosee-card:hover {{
        border-color: rgba(155,109,255,0.45);
        box-shadow:
            0 8px 40px rgba(155,109,255,0.18),
            0 1px 0 rgba(255,255,255,0.10) inset;
    }}
    .echosee-card-title {{
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        background: linear-gradient(135deg,
            {THEME['accent_purple']},
            {THEME['accent_pink']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 16px;
    }}

    /* ── Stat cards ── */
    .stat-card {{
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(155,109,255,0.20);
        border-radius: 16px;
        padding: 18px 20px;
        text-align: center;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        box-shadow:
            0 2px 20px rgba(155,109,255,0.08),
            0 1px 0 rgba(255,255,255,0.05) inset;
        position: relative;
        overflow: hidden;
        transition: box-shadow 0.3s, border-color 0.3s;
    }}
    .stat-card:hover {{
        border-color: rgba(255,110,199,0.30);
        box-shadow: 0 4px 30px rgba(155,109,255,0.15);
    }}
    .stat-card::after {{
        content: '';
        position: absolute;
        bottom: 0; left: 15%; right: 15%;
        height: 1px;
        background: linear-gradient(90deg,
            transparent,
            rgba(155,109,255,0.40),
            rgba(255,110,199,0.30),
            transparent);
    }}
    .stat-value {{
        font-size: 34px;
        font-weight: 800;
        line-height: 1.1;
        margin: 8px 0 5px 0;
        filter: drop-shadow(0 0 10px currentColor);
    }}
    .stat-label {{
        font-size: 12px;
        color: {THEME['text_muted']};
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-weight: 600;
    }}

    /* ── Chat bubbles ── */
    .chat-user {{
        background: linear-gradient(135deg,
            rgba(155,109,255,0.18),
            rgba(255,110,199,0.10));
        border: 1px solid rgba(155,109,255,0.32);
        border-radius: 18px 18px 4px 18px;
        padding: 14px 20px;
        margin: 12px 0 12px 40px;
        font-size: 15px;
        line-height: 1.6;
        backdrop-filter: blur(12px);
        box-shadow: 0 2px 20px rgba(155,109,255,0.14);
    }}
    .chat-ai {{
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(192,132,252,0.22);
        border-radius: 18px 18px 18px 4px;
        padding: 14px 20px;
        margin: 12px 40px 12px 0;
        font-size: 15px;
        line-height: 1.6;
        backdrop-filter: blur(12px);
        box-shadow: 0 2px 20px rgba(192,132,252,0.10);
    }}
    .chat-label {{
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.2px;
        margin-bottom: 6px;
        text-transform: uppercase;
    }}
    .chat-label-user {{
        background: linear-gradient(135deg,
            {THEME['accent_purple']}, {THEME['accent_pink']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}
    .chat-label-ai {{
        background: linear-gradient(135deg,
            {THEME['accent_violet']}, {THEME['accent_cyan']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}

    /* ── Live transcription ── */
    .live-transcript {{
        background: rgba(155,109,255,0.06);
        border: 1px solid rgba(155,109,255,0.32);
        border-radius: 12px;
        padding: 14px 20px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 15px;
        color: {THEME['accent_violet']};
        min-height: 54px;
        backdrop-filter: blur(12px);
        box-shadow:
            0 0 24px rgba(155,109,255,0.10),
            0 1px 0 rgba(255,255,255,0.04) inset;
        animation: glow-pulse 2.5s ease-in-out infinite;
    }}
    @keyframes glow-pulse {{
        0%, 100% {{
            border-color: rgba(155,109,255,0.32);
            box-shadow: 0 0 24px rgba(155,109,255,0.10);
        }}
        50% {{
            border-color: rgba(255,110,199,0.55);
            box-shadow:
                0 0 35px rgba(155,109,255,0.22),
                0 0 70px rgba(255,110,199,0.10);
        }}
    }}

    /* ── Status badges ── */
    .badge {{
        display: inline-block;
        padding: 5px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        backdrop-filter: blur(10px);
    }}
    .badge-active {{
        background: rgba(74,222,128,0.12);
        color: {THEME['success']};
        border: 1px solid rgba(74,222,128,0.32);
        box-shadow: 0 0 14px rgba(74,222,128,0.18);
    }}
    .badge-standby {{
        background: rgba(124,107,158,0.12);
        color: {THEME['text_muted']};
        border: 1px solid rgba(124,107,158,0.28);
    }}
    .badge-off {{
        background: rgba(248,113,113,0.12);
        color: {THEME['danger']};
        border: 1px solid rgba(248,113,113,0.28);
    }}

    /* ── Sound event rows ── */
    .sound-event {{
        background: rgba(255,255,255,0.03);
        border-left: 3px solid {THEME['accent_violet']};
        border-radius: 0 12px 12px 0;
        padding: 10px 16px;
        margin: 7px 0;
        font-size: 14px;
        backdrop-filter: blur(10px);
    }}

    /* ── Lip caption ── */
    .lip-caption {{
        background: linear-gradient(135deg,
            rgba(255,110,199,0.12),
            rgba(155,109,255,0.06));
        border: 1px solid rgba(255,110,199,0.28);
        border-radius: 12px;
        padding: 16px 20px;
        font-size: 17px;
        font-weight: 600;
        text-align: center;
        color: {THEME['accent_pink']};
        min-height: 58px;
        backdrop-filter: blur(12px);
        box-shadow: 0 2px 20px rgba(255,110,199,0.10);
    }}

    /* ── Log console ── */
    .log-console {{
        background: rgba(5,3,15,0.85);
        border: 1px solid rgba(155,109,255,0.18);
        border-radius: 12px;
        padding: 16px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 13px;
        max-height: 240px;
        overflow-y: auto;
        line-height: 1.9;
        backdrop-filter: blur(12px);
    }}
    .log-info  {{ color: {THEME['accent_violet']}; }}
    .log-warn  {{ color: {THEME['warning']}; }}
    .log-error {{ color: {THEME['danger']}; }}
    .log-time  {{ color: {THEME['text_muted']}; opacity: 0.7; }}

    /* ── Buttons ── */
    .stButton > button {{
        background: linear-gradient(135deg,
            rgba(155,109,255,0.75),
            rgba(255,110,199,0.55));
        color: #F0E6FF;
        border: 1px solid rgba(155,109,255,0.45);
        border-radius: 12px;
        padding: 12px 20px;
        font-weight: 700;
        font-size: 15px;
        letter-spacing: 0.5px;
        backdrop-filter: blur(12px);
        transition: all 0.25s ease;
        width: 100%;
        box-shadow:
            0 4px 18px rgba(155,109,255,0.22),
            0 1px 0 rgba(255,255,255,0.08) inset;
    }}
    .stButton > button:hover {{
        background: linear-gradient(135deg,
            rgba(155,109,255,1.0),
            rgba(255,110,199,0.85));
        transform: translateY(-2px);
        box-shadow:
            0 10px 30px rgba(155,109,255,0.40),
            0 0 50px rgba(255,110,199,0.18),
            0 1px 0 rgba(255,255,255,0.12) inset;
        border-color: rgba(255,110,199,0.55);
    }}
    .stButton > button:active {{
        transform: translateY(0px);
        box-shadow: 0 2px 10px rgba(155,109,255,0.25);
    }}

    /* ── Header ── */
    .echosee-header {{
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 8px 0 22px 0;
        border-bottom: 1px solid rgba(155,109,255,0.18);
        margin-bottom: 24px;
    }}
    .echosee-logo {{
        font-size: 32px;
        font-weight: 900;
        background: linear-gradient(135deg,
            #C084FC 0%,
            #9B6DFF 30%,
            #FF6EC7 65%,
            #C084FC 100%);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        filter: drop-shadow(0 0 25px rgba(155,109,255,0.50));
        letter-spacing: -0.5px;
        animation: logo-shimmer 4s linear infinite;
    }}
    @keyframes logo-shimmer {{
        0%   {{ background-position: 0% center; }}
        100% {{ background-position: 200% center; }}
    }}

    /* ── Selectbox ── */
    .stSelectbox > div > div {{
        background: rgba(255,255,255,0.04) !important;
        border-color: rgba(155,109,255,0.28) !important;
        border-radius: 12px !important;
        color: {THEME['text_primary']} !important;
        font-size: 14px !important;
        backdrop-filter: blur(12px);
    }}

    /* ── Text input ── */
    .stTextInput > div > div > input {{
        background: rgba(255,255,255,0.04) !important;
        border-color: rgba(155,109,255,0.28) !important;
        border-radius: 12px !important;
        color: {THEME['text_primary']} !important;
        font-size: 14px !important;
        backdrop-filter: blur(12px);
    }}

    /* ── File uploader ── */
    .stFileUploader > div {{
        background: rgba(155,109,255,0.05) !important;
        border: 1px dashed rgba(155,109,255,0.35) !important;
        border-radius: 14px !important;
        backdrop-filter: blur(12px);
        font-size: 14px !important;
    }}

    /* ── Slider ── */
    .stSlider > div > div > div > div {{
        background: linear-gradient(135deg,
            {THEME['accent_purple']},
            {THEME['accent_pink']}) !important;
    }}

    /* ── Audio player ── */
    audio {{
        width: 100%;
        border-radius: 12px;
        filter: hue-rotate(260deg) saturate(1.4);
    }}

    /* ── Plotly chart ── */
    .js-plotly-plot .plotly {{
        border-radius: 14px;
        overflow: hidden;
    }}

    /* ── Progress bar ── */
    .stProgress > div > div > div > div {{
        background: linear-gradient(90deg,
            {THEME['accent_purple']},
            {THEME['accent_pink']}) !important;
    }}

    /* ── Scrollbar ── */
    ::-webkit-scrollbar       {{ width: 5px; height: 5px; }}
    ::-webkit-scrollbar-track {{ background: rgba(10,8,25,0.50); border-radius: 4px; }}
    ::-webkit-scrollbar-thumb {{
        background: linear-gradient(180deg,
            rgba(155,109,255,0.60),
            rgba(255,110,199,0.40));
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: linear-gradient(180deg,
            rgba(155,109,255,0.90),
            rgba(255,110,199,0.70));
    }}

    /* ── Divider ── */
    hr {{
        border: none;
        border-top: 1px solid rgba(155,109,255,0.18);
        margin: 16px 0;
    }}

    /* ── Alerts ── */
    .stSuccess {{
        background: rgba(74,222,128,0.08) !important;
        border: 1px solid rgba(74,222,128,0.28) !important;
        border-radius: 12px !important;
        font-size: 14px !important;
    }}
    .stError {{
        background: rgba(248,113,113,0.08) !important;
        border: 1px solid rgba(248,113,113,0.28) !important;
        border-radius: 12px !important;
        font-size: 14px !important;
    }}
    .stWarning {{
        background: rgba(251,191,36,0.08) !important;
        border: 1px solid rgba(251,191,36,0.28) !important;
        border-radius: 12px !important;
        font-size: 14px !important;
    }}
    .stInfo {{
        background: rgba(155,109,255,0.08) !important;
        border: 1px solid rgba(155,109,255,0.28) !important;
        border-radius: 12px !important;
        font-size: 14px !important;
    }}

    /* ── Metric widget ── */
    [data-testid="stMetric"] {{
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(155,109,255,0.20);
        border-radius: 16px;
        padding: 18px;
        backdrop-filter: blur(16px);
    }}
    [data-testid="stMetricValue"] {{
        font-size: 28px !important;
        font-weight: 800 !important;
        color: {THEME['accent_violet']} !important;
    }}
    [data-testid="stMetricLabel"] {{
        font-size: 13px !important;
        color: {THEME['text_muted']} !important;
    }}

    /* ── Tab styling ── */
    .stTabs [data-baseweb="tab-list"] {{
        background: rgba(255,255,255,0.03);
        border-radius: 14px;
        padding: 5px;
        gap: 4px;
        border: 1px solid rgba(155,109,255,0.18);
        backdrop-filter: blur(12px);
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 10px;
        color: {THEME['text_muted']};
        font-weight: 600;
        font-size: 15px;
        padding: 8px 18px;
        transition: all 0.2s;
    }}
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg,
            rgba(155,109,255,0.28),
            rgba(255,110,199,0.18)) !important;
        color: {THEME['text_primary']} !important;
        border: 1px solid rgba(155,109,255,0.35) !important;
        box-shadow: 0 2px 12px rgba(155,109,255,0.20) !important;
    }}

    /* ── Checkbox ── */
    .stCheckbox > label {{
        font-size: 14px !important;
        color: {THEME['text_primary']} !important;
    }}

    /* ── Radio ── */
    .stRadio > label {{
        font-size: 14px !important;
        color: {THEME['text_primary']} !important;
    }}

    /* ── Markdown text ── */
    .stMarkdown p {{
        font-size: 15px;
        line-height: 1.7;
        color: {THEME['text_primary']};
    }}
    .stMarkdown h1 {{
        font-size: 26px !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg,
            {THEME['accent_purple']}, {THEME['accent_pink']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}
    .stMarkdown h2 {{
        font-size: 21px !important;
        font-weight: 700 !important;
        color: {THEME['accent_violet']} !important;
    }}
    .stMarkdown h3 {{
        font-size: 18px !important;
        font-weight: 600 !important;
        color: {THEME['accent_pink']} !important;
    }}

    /* ── Code blocks ── */
    .stMarkdown code {{
        background: rgba(155,109,255,0.12) !important;
        border: 1px solid rgba(155,109,255,0.25) !important;
        border-radius: 6px !important;
        color: {THEME['accent_cyan']} !important;
        font-size: 13px !important;
        padding: 2px 8px !important;
    }}
    </style>
    """, unsafe_allow_html=True)