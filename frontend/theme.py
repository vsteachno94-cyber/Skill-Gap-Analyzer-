"""Design system, Light/Dark CSS tokens, and responsive Streamlit styling."""

import streamlit as st


DARK_TOKENS = {
    "bg": "#080C14",
    "bg_elevated": "#0F1624",
    "surface": "#121A2A",
    "surface_alt": "#162033",
    "surface_hover": "#1B263B",
    "glass": "rgba(15, 22, 36, 0.78)",
    "border": "#22304A",
    "border_strong": "#334669",
    "text": "#F1F5F9",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "text_subtle": "#64748B",
    "accent": "#6366F1",
    "accent_hover": "#818CF8",
    "accent_cyan": "#06B6D4",
    "accent_dim": "rgba(99, 102, 241, 0.16)",
    "green": "#10B981",
    "green_dim": "rgba(16, 185, 129, 0.15)",
    "yellow": "#F59E0B",
    "yellow_dim": "rgba(245, 158, 11, 0.16)",
    "red": "#EF4444",
    "red_dim": "rgba(239, 68, 68, 0.16)",
    "shadow_sm": "0 2px 8px rgba(0, 0, 0, 0.28)",
    "shadow_md": "0 12px 32px -8px rgba(0, 0, 0, 0.48)",
    "mesh_1": "rgba(99, 102, 241, 0.14)",
    "mesh_2": "rgba(6, 182, 212, 0.10)",
}

LIGHT_TOKENS = {
    "bg": "#F4F7FB",
    "bg_elevated": "#FFFFFF",
    "surface": "#FFFFFF",
    "surface_alt": "#F8FAFC",
    "surface_hover": "#F1F5F9",
    "glass": "rgba(255, 255, 255, 0.86)",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text": "#0F172A",
    "text_secondary": "#334155",
    "text_muted": "#64748B",
    "text_subtle": "#94A3B8",
    "accent": "#4F46E5",
    "accent_hover": "#4338CA",
    "accent_cyan": "#0284C7",
    "accent_dim": "rgba(79, 70, 229, 0.12)",
    "green": "#059669",
    "green_dim": "rgba(5, 150, 105, 0.12)",
    "yellow": "#D97706",
    "yellow_dim": "rgba(217, 119, 6, 0.12)",
    "red": "#DC2626",
    "red_dim": "rgba(220, 38, 38, 0.12)",
    "shadow_sm": "0 1px 3px rgba(15, 23, 42, 0.06), 0 4px 12px rgba(15, 23, 42, 0.04)",
    "shadow_md": "0 12px 30px -10px rgba(15, 23, 42, 0.10)",
    "mesh_1": "rgba(79, 70, 229, 0.08)",
    "mesh_2": "rgba(2, 132, 199, 0.07)",
}


def get_tokens(theme_mode: str) -> dict:
    """Return color tokens for 'dark' or 'light' theme."""
    return LIGHT_TOKENS if theme_mode == "light" else DARK_TOKENS


def inject_theme(theme_mode: str) -> None:
    """Inject Google Fonts and full responsive SaaS CSS for the active theme."""
    t = get_tokens(theme_mode)

    st.markdown(
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&'
        'family=JetBrains+Mono:wght@500;600;700&'
        'family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">',
        unsafe_allow_html=True,
    )

    css = f"""
<style>
:root {{
    --bg: {t["bg"]};
    --bg-elevated: {t["bg_elevated"]};
    --surface: {t["surface"]};
    --surface-alt: {t["surface_alt"]};
    --surface-hover: {t["surface_hover"]};
    --glass: {t["glass"]};
    --border: {t["border"]};
    --border-strong: {t["border_strong"]};
    --text: {t["text"]};
    --text-secondary: {t["text_secondary"]};
    --text-muted: {t["text_muted"]};
    --text-subtle: {t["text_subtle"]};
    --accent: {t["accent"]};
    --accent-hover: {t["accent_hover"]};
    --accent-cyan: {t["accent_cyan"]};
    --accent-dim: {t["accent_dim"]};
    --green: {t["green"]};
    --green-dim: {t["green_dim"]};
    --yellow: {t["yellow"]};
    --yellow-dim: {t["yellow_dim"]};
    --red: {t["red"]};
    --red-dim: {t["red_dim"]};
    --shadow-sm: {t["shadow_sm"]};
    --shadow-md: {t["shadow_md"]};
    --mesh-1: {t["mesh_1"]};
    --mesh-2: {t["mesh_2"]};
}}

/* ---------- Animations ---------- */
@keyframes fadeSlideUp {{
    from {{ opacity: 0; transform: translateY(10px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

@keyframes pulseSoft {{
    0%, 100% {{ opacity: 1; }}
    50% {{ opacity: 0.65; }}
}}

@keyframes shimmer {{
    0% {{ background-position: -200% 0; }}
    100% {{ background-position: 200% 0; }}
}}

/* ---------- Base & Typography ---------- */
html, body, .stApp, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text);
}}

h1, h2, h3, h4, .font-display {{
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -0.02em;
}}

.mono {{
    font-family: 'JetBrains Mono', monospace !important;
}}

.stApp {{
    background-color: var(--bg) !important;
    background-image:
        radial-gradient(ellipse 80% 50% at 15% -10%, var(--mesh-1), transparent 60%),
        radial-gradient(ellipse 65% 45% at 90% 5%, var(--mesh-2), transparent 55%) !important;
    background-attachment: fixed !important;
}}

/* Keep sidebar toggle accessible while hiding noisy Streamlit chrome */
#MainMenu, footer {{ visibility: hidden; height: 0; }}
header[data-testid="stHeader"] {{
    background: transparent !important;
    backdrop-filter: none !important;
}}
[data-testid="stDecoration"] {{ display: none !important; }}

.block-container {{
    max-width: 1120px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 3rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    animation: fadeSlideUp 0.35s ease-out;
}}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {{
    background-color: var(--bg-elevated) !important;
    border-right: 1px solid var(--border) !important;
}}
section[data-testid="stSidebar"] > div {{
    padding-top: 1.25rem !important;
}}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div {{
    color: var(--text);
}}

.sidebar-brand {{
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.35rem 0.25rem 0.9rem 0.25rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1rem;
}}
.sidebar-logo {{
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, var(--accent), var(--accent-cyan));
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    box-shadow: 0 4px 14px var(--accent-dim);
    flex-shrink: 0;
}}
.sidebar-title {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 0.98rem;
    line-height: 1.2;
    color: var(--text);
}}
.sidebar-sub {{
    font-size: 0.73rem;
    color: var(--text-muted);
}}

.sidebar-section-label {{
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-subtle);
    margin: 1rem 0 0.45rem 0.2rem;
}}

.sidebar-profile-card {{
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.85rem;
    margin-top: 0.75rem;
}}

/* ---------- Top Navbar ---------- */
.top-navbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    background: var(--glass);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0.65rem 1rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--shadow-sm);
}}
.nav-brand {{
    display: flex;
    align-items: center;
    gap: 0.65rem;
}}
.nav-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    background: var(--accent-dim);
    color: var(--accent);
    border: 1px solid rgba(99, 102, 241, 0.25);
}}
.nav-user-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 0.3rem 0.75rem;
    border-radius: 999px;
    background: var(--surface-alt);
    border: 1px solid var(--border);
    color: var(--text);
}}
.status-dot-live {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 0 3px var(--green-dim);
}}

/* ---------- Hero Banner ---------- */
.hero-banner {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface-alt) 100%);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 1.65rem 1.85rem;
    margin-bottom: 1.35rem;
    box-shadow: var(--shadow-md);
    animation: fadeSlideUp 0.4s ease-out;
}}
.hero-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent);
    background: var(--accent-dim);
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 0.7rem;
}}
.hero-heading {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.45rem, 2.5vw, 2.05rem);
    font-weight: 800;
    line-height: 1.18;
    margin: 0 0 0.45rem 0;
    color: var(--text);
}}
.hero-gradient-text {{
    background: linear-gradient(90deg, var(--accent), var(--accent-cyan));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}
.hero-desc {{
    color: var(--text-muted);
    font-size: 0.94rem;
    line-height: 1.55;
    max-width: 680px;
    margin: 0;
}}
.hero-meta-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.65rem;
    margin-top: 1rem;
}}
.hero-meta-chip {{
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--text-secondary);
    background: var(--bg);
    border: 1px solid var(--border);
    padding: 0.3rem 0.7rem;
    border-radius: 8px;
}}

/* ---------- Stage Tracker ---------- */
.tracker-wrap {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0.9rem 1.2rem;
    margin-bottom: 1.4rem;
    box-shadow: var(--shadow-sm);
}}
.tracker {{
    display: flex;
    align-items: center;
    justify-content: space-between;
}}
.tracker-step {{
    display: flex;
    align-items: center;
    gap: 0.55rem;
    font-size: 0.82rem;
    color: var(--text-muted);
    font-weight: 500;
    white-space: nowrap;
}}
.tracker-dot {{
    width: 26px;
    height: 26px;
    border-radius: 50%;
    border: 1.5px solid var(--border-strong);
    background: var(--surface-alt);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--text-muted);
    transition: all 0.25s ease;
}}
.tracker-step.active .tracker-dot {{
    border-color: var(--accent);
    background: linear-gradient(135deg, var(--accent), var(--accent-cyan));
    color: #fff;
    box-shadow: 0 0 0 4px var(--accent-dim);
}}
.tracker-step.active {{
    color: var(--text);
    font-weight: 600;
}}
.tracker-step.done .tracker-dot {{
    border-color: var(--green);
    background: var(--green);
    color: #fff;
}}
.tracker-step.done {{
    color: var(--text-secondary);
}}
.tracker-line {{
    flex: 1;
    height: 2px;
    background: var(--border);
    margin: 0 10px;
    border-radius: 2px;
}}
.tracker-line.done {{
    background: linear-gradient(90deg, var(--green), var(--accent));
}}

/* ---------- Premium Cards & KPIs ---------- */
.saas-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.35rem 1.45rem;
    margin-bottom: 1rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    animation: fadeSlideUp 0.3s ease-out;
}}
.saas-card:hover {{
    border-color: var(--border-strong);
}}
.card-interactive:hover {{
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
    border-color: var(--accent);
}}

.card-eyebrow {{
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.55rem;
}}

.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin-bottom: 1.2rem;
}}
.kpi-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.05rem 1.15rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.2s ease, border-color 0.2s ease;
}}
.kpi-card:hover {{
    transform: translateY(-2px);
    border-color: var(--border-strong);
}}
.kpi-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.55rem;
}}
.kpi-label {{
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
}}
.kpi-icon-box {{
    width: 30px;
    height: 30px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
}}
.kpi-val {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1.1;
}}
.kpi-sub {{
    font-size: 0.75rem;
    color: var(--text-muted);
    margin-top: 0.3rem;
}}

/* ---------- Role Cards ---------- */
.role-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.1rem 1.2rem;
    margin-bottom: 0.35rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.18s ease, border-color 0.18s ease;
}}
.role-card:hover {{
    border-color: var(--accent);
    transform: translateY(-2px);
}}
.role-card-selected {{
    border: 1.5px solid var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-dim) !important;
}}
.role-title {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 0.25rem;
}}
.role-meta {{
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 0.6rem;
}}

/* ---------- Skill Tags / Badges ---------- */
.tag-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
}}
.tag {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.79rem;
    font-weight: 500;
    padding: 0.32rem 0.72rem;
    border-radius: 999px;
    border: 1px solid var(--border);
    transition: transform 0.15s ease;
}}
.tag:hover {{
    transform: translateY(-1px);
}}
.tag-green {{
    background: var(--green-dim);
    border-color: rgba(16, 185, 129, 0.35);
    color: var(--green);
}}
.tag-amber {{
    background: var(--yellow-dim);
    border-color: rgba(245, 158, 11, 0.35);
    color: var(--yellow);
}}
.tag-red {{
    background: var(--red-dim);
    border-color: rgba(239, 68, 68, 0.35);
    color: var(--red);
}}
.tag-accent {{
    background: var(--accent-dim);
    border-color: rgba(99, 102, 241, 0.32);
    color: var(--accent);
}}
.tag-muted {{
    background: var(--surface-alt);
    border-color: var(--border);
    color: var(--text-secondary);
}}

/* ---------- Key-Value Rows & Progress Bar ---------- */
.stat-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.58rem 0;
    border-bottom: 1px solid var(--border);
    font-size: 0.88rem;
}}
.stat-row:last-child {{ border-bottom: none; }}
.stat-row .k {{ color: var(--text-muted); }}
.stat-row .v {{ color: var(--text); font-weight: 600; }}

.bar-track {{
    width: 100%;
    height: 11px;
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 999px;
    overflow: hidden;
    margin: 0.65rem 0 0.4rem 0;
}}
.bar-fill {{
    height: 100%;
    background: linear-gradient(90deg, var(--accent), var(--accent-cyan), var(--green));
    border-radius: 999px;
    transition: width 0.65s cubic-bezier(0.22, 1, 0.36, 1);
}}

.status-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    padding: 0.38rem 0.85rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 700;
}}
.status-ready {{ background: var(--green-dim); color: var(--green); border: 1px solid rgba(16, 185, 129, 0.35); }}
.status-mid {{ background: var(--yellow-dim); color: var(--yellow); border: 1px solid rgba(245, 158, 11, 0.35); }}
.status-begin {{ background: var(--red-dim); color: var(--red); border: 1px solid rgba(239, 68, 68, 0.35); }}

/* ---------- Loading Skeleton ---------- */
.skeleton-bar {{
    height: 12px;
    border-radius: 6px;
    background: linear-gradient(90deg, var(--surface-alt) 25%, var(--surface-hover) 50%, var(--surface-alt) 75%);
    background-size: 200% 100%;
    animation: shimmer 1.4s infinite;
}}

/* ---------- Footer ---------- */
.app-footer {{
    margin-top: 2.5rem;
    padding: 1.25rem 0.25rem 0.5rem 0.25rem;
    border-top: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    font-size: 0.8rem;
    color: var(--text-muted);
}}

/* =========================================================
   STREAMLIT NATIVE WIDGET OVERRIDES (Theme-Aware)
   ========================================================= */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    box-shadow: var(--shadow-sm) !important;
}}

div[data-testid="stTextInput"] > div,
div[data-testid="stNumberInput"] > div {{
    background-color: var(--surface-alt) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}}
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {{
    background-color: transparent !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    caret-color: var(--text) !important;
    font-size: 0.92rem !important;
}}
div[data-testid="stTextInput"] input::placeholder {{
    color: var(--text-subtle) !important;
    opacity: 1 !important;
}}
div[data-testid="stTextInput"] > div:focus-within,
div[data-testid="stNumberInput"] > div:focus-within {{
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-dim) !important;
}}
div[data-testid="stNumberInput"] button {{
    background-color: var(--surface-alt) !important;
    border: none !important;
    border-left: 1px solid var(--border) !important;
    color: var(--text) !important;
}}
div[data-testid="stNumberInput"] button svg {{ fill: var(--text) !important; }}

/* Selectbox & Multiselect */
div[data-baseweb="select"] > div {{
    background-color: var(--surface-alt) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}}
div[data-baseweb="select"] span,
div[data-baseweb="select"] input {{
    color: var(--text) !important;
}}
ul[role="listbox"], div[data-baseweb="popover"] > div {{
    background-color: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}}
li[role="option"] {{ color: var(--text) !important; }}
li[role="option"]:hover {{ background-color: var(--surface-hover) !important; }}

/* Buttons */
div[data-testid="stButton"] button,
div[data-testid="stDownloadButton"] button {{
    background-color: var(--surface-alt);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.87rem;
    padding: 0.52rem 1rem;
    transition: all 0.16s ease;
}}
div[data-testid="stButton"] button:hover,
div[data-testid="stDownloadButton"] button:hover {{
    background-color: var(--surface-hover);
    border-color: var(--border-strong);
    color: var(--text);
    transform: translateY(-1px);
}}
div[data-testid="stButton"] button[kind="primary"] {{
    background: linear-gradient(135deg, var(--accent), var(--accent-cyan)) !important;
    border: none !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 14px var(--accent-dim);
}}
div[data-testid="stButton"] button[kind="primary"]:hover {{
    filter: brightness(1.08);
    transform: translateY(-1px);
}}

/* Tabs */
button[data-baseweb="tab"] {{
    color: var(--text-muted) !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding-bottom: 0.6rem !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: var(--accent) !important;
}}
div[data-baseweb="tab-highlight"] {{
    background-color: var(--accent) !important;
}}
div[data-baseweb="tab-border"] {{
    background-color: var(--border) !important;
}}

/* Expanders */
div[data-testid="stExpander"] {{
    background-color: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    overflow: hidden;
}}
div[data-testid="stExpander"] summary {{
    color: var(--text) !important;
    font-weight: 600 !important;
}}
div[data-testid="stExpander"] summary:hover {{
    background-color: var(--surface-alt) !important;
}}

/* Metrics */
div[data-testid="stMetric"] {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0.9rem 1.05rem;
    box-shadow: var(--shadow-sm);
}}
div[data-testid="stMetricValue"] {{
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
}}
div[data-testid="stMetricLabel"] {{
    color: var(--text-muted) !important;
    font-weight: 600 !important;
}}

/* Labels & Captions */
div[data-testid="stWidgetLabel"] p,
label {{
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
}}
[data-testid="stCaptionContainer"] p {{
    color: var(--text-muted) !important;
}}

/* Pills & Segmented Control */
div[data-testid="stPills"] button,
div[data-testid="stSegmentedControl"] button {{
    border-radius: 999px !important;
    border-color: var(--border) !important;
}}

/* ---------- Responsive Breakpoints ---------- */
@media (max-width: 900px) {{
    .kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}
@media (max-width: 640px) {{
    .block-container {{
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        padding-top: 1.5rem !important;
    }}
    .hero-banner {{
        padding: 1.2rem 1.15rem;
    }}
    .top-navbar {{
        flex-wrap: wrap;
        padding: 0.6rem 0.85rem;
    }}
    .kpi-grid {{
        grid-template-columns: 1fr;
    }}
    .tracker-step span {{
        display: none;
    }}
}}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)
