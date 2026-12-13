"""
app.py - DSS interface (Streamlit).  Modules follow the project PDF:
  A. Problem Definition   B. Data Input   C. Apply Decision Techniques   D. Results & Recommendation
Run:  streamlit run app.py

Nexora Team edition:
  * login / create-account screen first (or continue as guest)
  * the problem and the tables start EMPTY - the user types their own problem,
    or loads one of the ready examples (nothing was removed)
  * team name is fixed: Nexora Team
"""
import hashlib
import html
import io
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import auth
from dss_core import (AUTO, NONE, TREE_TIE_RULES, decision_matrix, decision_tree, explain_matrix,
                      explain_tree, validate_matrix, validate_tree)
from presets import CASE_NAME, MATRIX_PRESETS, TREE_PRESETS, matrix_frames, tree_frames
from ui_kit import HERO_SVG, ic, ic_uri, medal

TEAM = "Nexora Team"  # fixed - no longer editable

try:
    from PIL import Image
    _icon = Image.open(Path(__file__).with_name("assets") / "favicon.png")
except Exception:  # missing file / no Pillow -> a built-in icon is fine
    _icon = ":material/insights:"
st.set_page_config(page_title="DSS - Decision Support System | Nexora Team", page_icon=_icon, layout="wide")

_v = tuple(int(x) for x in st.__version__.split(".")[:2])
STRETCH = {"width": "stretch"} if _v >= (1, 49) else {"use_container_width": True}

INK, ACCENT, GREEN, AMBER, GREY, RED = "#2B2A33", "#F07F4B", "#3E9B63", "#F5A524", "#B8AFA8", "#D64545"
PALETTE = ["#F07F4B", "#2B2A33", "#F5B971", "#7FA886", "#C9694F", "#9A8FC4", "#5E9AAE", "#D9A441"]
DEFAULT = "Case study - Bakery expansion (team problem)"
BLANK = "Blank - enter my own data"
CASE_PROBLEM = ("The owner of a small bakery chain wants to grow the business. She can open a new "
                "branch, launch an online delivery service, or do nothing. The decision must "
                "balance profit, cost, risk, speed and brand presence.")
CASE_GOAL = "Choose the expansion option that gives the best overall result."
DEFAULT_CURRENCY = "EGP "

# ------------------------------------------------------------------ styling
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700;800&display=swap');
:root {--ink:#2B2A33; --muted:#8C7F77; --accent:#F07F4B; --accent2:#F9A97C; --line:#F1DCCB; --soft:#FFF4EA; --green:#3E9B63; --amber:#F5A524;}
html, body, [class*="css"], .stMarkdown, button, input, textarea {font-family: 'Inter', 'Segoe UI', system-ui, sans-serif !important; color: var(--ink);}
h1, h2, h3, h4, .hero h1, .sec, .kpi .v, .brand b, .login-h {font-family: 'Poppins', 'Inter', sans-serif !important;}
.stApp {background: radial-gradient(900px 420px at 6% -6%, #FFDCC4 0%, rgba(255,220,196,0) 62%), radial-gradient(760px 460px at 100% 4%, #FFD6BC 0%, rgba(255,214,188,0) 58%), linear-gradient(180deg,#FCEEE2 0%,#FDF7F0 100%);}
header[data-testid="stHeader"] {background: transparent;}
div[data-testid="stMainBlockContainer"], .block-container {max-width: 1260px; margin-top: 14px; padding: 1.4rem 2.2rem 1.6rem !important;
   background: rgba(255,255,255,.52); border: 1px solid rgba(255,255,255,.8); border-radius: 36px;
   box-shadow: 0 24px 60px rgba(196,110,60,.14), inset 0 1px 0 rgba(255,255,255,.9); backdrop-filter: blur(6px);}
@keyframes fadeUp {from {opacity:0; transform: translateY(10px);} to {opacity:1; transform:none;}}
@keyframes pop {0% {transform: scale(.97);} 60% {transform: scale(1.01);} 100% {transform: scale(1);}}
@keyframes floaty {0%,100% {transform: translateY(0);} 50% {transform: translateY(-7px);}}
.ic {display:inline-flex; vertical-align:middle; line-height:0;} .ic svg {display:block;}

.topbar {display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom: 10px;}
.logo-pill {display:inline-flex; align-items:center; gap:8px; border: 1.8px solid var(--ink); border-radius: 999px; padding: 5px 16px 5px 10px; font-size:.82rem; letter-spacing:.06em; background: rgba(255,255,255,.55);}
.user-chip {display:inline-flex; align-items:center; gap:8px; background:#fff; border:1px solid var(--line); border-radius:999px; padding:4px 14px 4px 8px; font-size:.82rem; font-weight:600; color: var(--ink); box-shadow:0 3px 10px rgba(196,110,60,.08);}

.hero {display:grid; grid-template-columns: 1.1fr .9fr; align-items:center; gap: 10px; padding: 8px 6px 4px; animation: fadeUp .6s both;}
.hero .eyebrow {display:inline-flex; align-items:center; gap:8px; font-size:.78rem; font-weight:700; letter-spacing:.16em; color: var(--accent); text-transform:uppercase; margin-bottom: 8px;}
.hero h1 {margin:0; font-size: clamp(1.9rem, 3.4vw, 3rem); line-height:1.08; font-weight: 800; letter-spacing:-.01em; color: var(--ink); text-transform: uppercase;}
.hero p {margin: 14px 0 14px; max-width: 520px; color: var(--muted); font-size: .98rem; line-height:1.55;}
.hero-art {width:100%; height:auto; max-height: 300px; animation: floaty 7s ease-in-out infinite;}
.pill {display:inline-flex; align-items:center; gap:6px; background:#fff; border: 1px solid var(--line); padding: 5px 13px; border-radius: 999px; font-size:.8rem; font-weight:600; margin: 3px 6px 0 0; color: var(--ink); box-shadow:0 3px 10px rgba(196,110,60,.08);}
.pill.ok {background:#EAF6EE; border-color:#BFE0CA; color:#24593A;} .pill.bad {background:#FDEDEA; border-color:#F3C3BA; color:#8A2E22;}

.stepper {display:flex; gap:12px; margin: 14px 0 8px; flex-wrap: wrap;}
.step {flex:1; min-width: 150px; background:rgba(255,255,255,.85); border:1px solid var(--line); border-radius: 18px; padding: 10px 14px; display:flex; align-items:center; gap:11px;
       box-shadow: 0 6px 16px rgba(196,110,60,.08); animation: fadeUp .5s both;}
.step .dot {width: 32px; height: 32px; border-radius: 50%; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:.9rem; background:#F3E6DB; color:#7B6C63; flex:none;}
.step.done .dot {background: linear-gradient(135deg, var(--accent2), var(--accent)); color:#fff; box-shadow: 0 4px 10px rgba(240,127,75,.4);}
.step.warn .dot {background: #F8DDB2; color:#8A5A12;}
.step .t {font-weight: 700; color: var(--ink); font-size:.92rem; line-height:1.15;} .step .s {font-size:.76rem; color: var(--muted);}

[role="tablist"] {gap: 6px; background: #FBE6D5; padding: 5px; border-radius: 999px; border: 0; overflow-x:auto;}
[role="tablist"] [role="tab"] {border-radius: 999px !important; padding: 8px 18px !important; font-weight: 600 !important; color: #7B6C63 !important; background: transparent !important; white-space:nowrap; display:inline-flex; align-items:center;}
[role="tablist"] [role="tab"] p {margin:0; color: inherit; font-weight:600;}
[role="tablist"] [role="tab"][aria-selected="true"] {background: #fff !important; color: var(--accent) !important; box-shadow: 0 4px 12px rgba(196,110,60,.18);}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"], [role="tablist"] > div[aria-hidden="true"], .react-aria-SelectionIndicator {display:none !important;}
[role="tablist"] [role="tab"]::before {content:""; display:inline-block; flex:none; width:22px; height:22px; margin-right:8px; background-size:contain; background-repeat:no-repeat;}
[role="tablist"] > [role="tab"]:nth-of-type(1)::before {background-image: __I_PROBLEM__;}
[role="tablist"] > [role="tab"]:nth-of-type(2)::before {background-image: __I_DATA__;}
[role="tablist"] > [role="tab"]:nth-of-type(3)::before {background-image: __I_TECH__;}
[role="tablist"] > [role="tab"]:nth-of-type(4)::before {background-image: __I_RESULT__;}
[role="tabpanel"] [role="tablist"] > [role="tab"]:nth-of-type(1)::before {background-image: __I_DATA__;}
[role="tabpanel"] [role="tablist"] > [role="tab"]:nth-of-type(2)::before {background-image: __I_TREE__;}
[role="tabpanel"] [role="tablist"] > [role="tab"]:nth-of-type(3)::before, [role="tabpanel"] [role="tablist"] > [role="tab"]:nth-of-type(4)::before {display:none;}

div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .sec), div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .login-card-h)
   {border-radius: 26px !important; border-color: var(--line) !important; background: rgba(255,255,255,.86); box-shadow: 0 10px 28px rgba(196,110,60,.10); padding: 12px 16px;}
.sec {display:flex; align-items:center; gap:11px; font-size:1.2rem; font-weight:700; color: var(--ink); margin: 2px 0 10px;}
.sec .num {width:34px; height:34px; border-radius:12px; background: linear-gradient(135deg, var(--accent2), var(--accent)); color:#fff; display:flex; align-items:center; justify-content:center; font-size:.95rem; box-shadow: 0 5px 12px rgba(240,127,75,.35);}
.tag {font-family:'Inter'; font-size:.7rem; font-weight:700; text-transform:uppercase; letter-spacing:.07em; padding:3px 11px; border-radius: 999px; background:#FFE6D6; color:#B4531F;}
.tag.b {background:#EFE9F7; color:#5B4B8A;}
.hint {color: var(--muted); font-size:.88rem;}

.card {background:#fff; border:1px solid var(--line); border-radius:22px; padding:16px 18px; box-shadow:0 6px 18px rgba(196,110,60,.08); margin-bottom:12px; animation: fadeUp .5s both; transition: transform .2s, box-shadow .2s;}
.card:hover {transform: translateY(-2px); box-shadow: 0 14px 28px rgba(196,110,60,.14);}
.card h4 {margin:0 0 9px; color: var(--ink); font-size: 1rem; font-weight:700; display:flex; align-items:center; gap:9px;}
.chip {display:inline-block; background:#FFE9DA; color:#B4531F; border-radius:999px; padding:4px 13px; margin:3px 5px 3px 0; font-size:.86rem; font-weight:600;}
.chip.c2 {background:#EFE9F7; color:#5B4B8A;}
.none {color:#B3A59C; font-size:.88rem; font-style:italic;}

.empty {display:flex; align-items:center; gap:16px; background: linear-gradient(135deg,#FFF6EC,#FFEBDB); border:1.5px dashed #F2B78F; border-radius:22px; padding:16px 20px; margin: 4px 0 12px; animation: fadeUp .5s both;}
.empty > div > b {font-family:'Poppins'; font-size:1.02rem;} .empty .d b {font-family:inherit; font-size:inherit; color:inherit;} .empty .d {color: var(--muted); font-size:.9rem; margin-top:2px;}

.kpi {background:#fff; border:1px solid var(--line); border-radius:22px; padding:14px 18px 14px 22px; min-height: 96px; box-shadow:0 6px 18px rgba(196,110,60,.08); position:relative; overflow:hidden; animation: fadeUp .5s both;}
.kpi:before {content:""; position:absolute; left:0; top:14px; bottom:14px; width:6px; border-radius:0 6px 6px 0; background: var(--c, var(--accent));}
.kpi .l {font-size:.72rem; color: var(--muted); text-transform:uppercase; letter-spacing:.08em; font-weight:700;}
.kpi .v {font-size:1.3rem; font-weight:700; color: var(--ink); line-height:1.25; margin-top:2px;}
.kpi .s {font-size:.8rem; color: var(--muted);}

.reco {background: linear-gradient(135deg,#F0F9F2,#DDF0E3); border:2px solid #86C79B; border-radius:26px; padding:22px 26px; animation: pop .6s both; box-shadow: 0 14px 32px rgba(62,155,99,.16);}
.reco h2 {margin:0 0 6px; color:#1F5A38; font-weight:700; display:flex; align-items:center; gap:10px;}
.warnbox {background: linear-gradient(135deg,#FFF8EA,#FDEBC8); border:2px solid #F2C46D; border-radius:26px; padding:20px 26px; animation: pop .6s both;}
.warnbox h2 {margin:0 0 6px; color:#8A5A12; font-weight:700; display:flex; align-items:center; gap:10px;}
.tie {display:flex; gap:12px; align-items:flex-start; background:#FFF4E8; border:1.5px solid #F4B27E; border-left-width: 7px; border-radius:18px; padding:12px 16px; margin: 8px 0 10px; animation: fadeUp .4s both; color:#7C3A12;}
.tie.bad {background:#FDEEEC; border-color:#EFA79D; color:#7F2A20;}
.tie b {color: inherit;}

.rank {display:flex; align-items:center; gap:12px; background:#fff; border:1px solid var(--line); border-radius:18px; padding:10px 14px; margin-bottom:9px; animation: fadeUp .5s both;}
.rank.win {border-color: #86C79B; background:#F2FAF4; box-shadow: 0 8px 20px rgba(62,155,99,.14);}
.rank .m {width:36px; display:flex; justify-content:center;}
.rank .n {font-weight:700; color: var(--ink);} .rank .val {font-weight:800; color: var(--ink); margin-left:auto; white-space:nowrap;}
.bar {height:8px; border-radius:999px; background:#F5E6DA; overflow:hidden; margin-top:6px;} .bar > div {height:100%; border-radius:999px; background: linear-gradient(90deg, var(--accent2), var(--accent));}
.rank.win .bar > div {background: linear-gradient(90deg, #6CBF88, var(--green));}
.badge {font-size:.66rem; font-weight:800; background:#FFE3CC; color:#B4531F; border-radius:999px; padding:2px 8px; margin-left:6px;}

.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {border-radius: 999px; font-weight:700; padding: .5rem 1.3rem; transition: transform .15s, box-shadow .15s; border:1.5px solid var(--line); background:#fff; color: var(--ink);}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {background: linear-gradient(135deg, #F59A68, #E8672F) !important; color:#fff !important; border:0 !important; box-shadow: 0 8px 18px rgba(232,103,47,.35);}
button[data-testid="stBaseButton-primary"] *, button[data-testid="stBaseButton-primaryFormSubmit"] * {color:#fff !important;}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {transform: translateY(-1px); box-shadow: 0 10px 20px rgba(240,127,75,.30); border-color: var(--accent2);}
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {color:#fff !important; border:0 !important;}
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="textarea"], textarea,
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"], [data-testid="stNumberInputContainer"], [data-testid="stSelectbox"] [role="group"]
   {border-radius: 16px !important; border-color: var(--line) !important; background-color:#fff !important;}
div[data-baseweb="input"]:focus-within > div, div[data-baseweb="select"]:focus-within > div, div[data-baseweb="textarea"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within, [data-testid="stSelectbox"] [role="group"]:focus-within {border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(240,127,75,.18) !important;}
div[data-testid="stAlert"] {border-radius: 18px;}
div[data-testid="stExpander"] {border-radius: 18px; border-color: var(--line);}

section[data-testid="stSidebar"] {background: rgba(255,250,245,.92); border-right: 1px solid var(--line);}
.brand {background: linear-gradient(135deg, var(--accent2), var(--accent)); color:#fff; border-radius:22px; padding:14px 16px; margin-bottom: 12px; display:flex; align-items:center; gap:12px; box-shadow: 0 10px 22px rgba(240,127,75,.32);}
.brand .lg {background:#fff; border-radius:14px; padding:6px;} .brand b {font-size:1.05rem; display:block; line-height:1.15;} .brand span.s {opacity:.95; font-size:.78rem;}
.guide {display:flex; gap:10px; align-items:flex-start; font-size:.84rem; color:#5E524B; margin: 7px 0;}
.guide i {font-style:normal; width:22px; height:22px; flex:none; border-radius:50%; background:#FFE3CE; color:#B4531F; font-weight:800; font-size:.74rem; display:flex; align-items:center; justify-content:center;}
.acct {background:#fff; border:1px solid var(--line); border-radius:16px; padding:9px 12px; font-size:.82rem; display:flex; align-items:center; gap:9px; margin: 6px 0 8px; word-break:break-all;}
.foot {text-align:center; color:#A89A90; font-size:.8rem; margin: 26px 0 4px;}

.login-h {font-size: clamp(1.9rem, 3.6vw, 2.9rem); line-height:1.08; font-weight:800; letter-spacing:-.01em; text-transform:uppercase; margin: 14px 0 6px;}
.login-sub {color: var(--muted); max-width: 460px; line-height:1.55; margin-bottom: 8px;}
.login-card-h {display:flex; align-items:center; gap:10px; font-family:'Poppins'; font-weight:700; font-size:1.3rem; margin-bottom:2px;}
@media (max-width: 900px) {.hero {grid-template-columns: 1fr;} .hero-art {max-height: 230px;} .block-container {padding:1rem 1rem 1.2rem !important; border-radius:26px;}}
@media (max-width: 700px) {.kpi .v {font-size:1.05rem;} .step {min-width: 46%;} .user-chip span.tx {display:none;}}
</style>
"""
for _k, _n in {"__I_PROBLEM__": "problem", "__I_DATA__": "data", "__I_TECH__": "tech", "__I_RESULT__": "result", "__I_TREE__": "tree"}.items():
    CSS = CSS.replace(_k, ic_uri(_n))
st.markdown(CSS, unsafe_allow_html=True)

TICK = ('<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 8.6c1.2.8 2.2 2 3 3.4 2-3.6 4.2-6.4 7-8.4"/></svg>')
XMARK = ('<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">'
         '<path d="M4 4.2c2.4 2.4 5 5 7.8 7.6M11.8 4c-2.4 2.4-5 5.2-7.6 7.8"/></svg>')


# ------------------------------------------------------------------ helpers
def clean_names(df, col):
    df = df.copy()
    df[col] = df[col].fillna("").astype(str).str.strip()
    return df[df[col] != ""].reset_index(drop=True)


def sig(*parts):
    return hashlib.md5(repr(parts).encode()).hexdigest()[:8]


def money(v, cur):
    return f"{cur}{v:,.0f}"


def esc(x):
    return html.escape(str(x))


def kpi(label, value, sub="", color=ACCENT):
    st.markdown(f'<div class="kpi" style="--c:{color}"><div class="l">{label}</div><div class="v">{value}</div>'
                f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)


def empty_card(title, text, icon="bulb"):
    return f'<div class="empty">{ic(icon, 44)}<div><b>{title}</b><div class="d">{text}</div></div></div>'


def sync_scores(live, crit_names, default=np.nan):
    out = pd.DataFrame({"Alternative": live["Alternative"].values})
    old = [c for c in live.columns if c != "Alternative"]
    same_len = len(old) == len(crit_names)
    for j, c in enumerate(crit_names):
        if c in old:
            out[c] = live[c].values
        elif same_len and j < len(old) and old[j] not in crit_names:
            out[c] = live[old[j]].values
        else:
            out[c] = default
    return out


def base_for(cache_name, slot_key, k, builder):
    cache = st.session_state.setdefault(cache_name, {})
    if st.session_state.get(slot_key) != k:
        cache.clear()
        cache[k] = builder()
        st.session_state[slot_key] = k
    elif k not in cache:
        cache[k] = builder()
    return cache[k]


def highlight_winner(winner, tied=()):
    def f(r):
        if r.name == winner:
            return ["background-color:#DDF0E3;font-weight:700"] * len(r)
        if r.name in tied:
            return ["background-color:#FFE9D6"] * len(r)
        return [""] * len(r)
    return f


def rank_rows(series, fmt, winner, tied=()):
    vals = series.to_numpy(dtype=float)
    lo, hi = min(0.0, vals.min()), vals.max()
    out = ""
    for i, (name, v) in enumerate(series.items()):
        width = max(5.0, (v - lo) / (hi - lo) * 100) if hi > lo else 100.0
        badge = '<span class="badge">TIE</span>' if name in tied else ""
        out += (f'<div class="rank {"win" if name == winner else ""}" style="animation-delay:{i * 0.07}s"><div class="m">{medal(i)}</div>'
                f'<div style="flex:1"><div class="n">{esc(name)}{badge}</div><div class="bar"><div style="width:{width:.0f}%"></div></div></div>'
                f'<div class="val">{fmt(v)}</div></div>')
    st.markdown(out, unsafe_allow_html=True)


def tie_box(res, metric):
    t = res["tie"]
    if not t["tied"]:
        return
    names = ", ".join(f"<b>{esc(n)}</b>" for n in t["tied"])
    if t["resolved"]:
        msg = (f"<b>Tie detected</b> - {names} have the same {metric}. "
               f"Tie-break rule used: <b>{esc(t['rule'])}</b> &rarr; winner <b>{esc(res['winner'])}</b>.")
        st.markdown(f'<div class="tie">{ic("scale", 26)}<div>{msg}</div></div>', unsafe_allow_html=True)
    else:
        rem = ", ".join(f"<b>{esc(n)}</b>" for n in (t["remaining"] or t["tied"]))
        msg = (f"<b>Unresolved tie</b> between {rem} (same {metric}). "
               f"{'Tie-break is off.' if t['log'] and 'switched off' in t['log'][0] else 'All tie-break criteria are equal too.'} "
               f"Showing <b>{esc(res['winner'])}</b> first only because of its position in the table - please decide manually or pick a tie-break rule in tab B.")
        st.markdown(f'<div class="tie bad">{ic("scale", 26)}<div>{msg}</div></div>', unsafe_allow_html=True)
    with st.expander("How the tie was handled"):
        for line in t["log"]:
            st.write("• " + line)


def style_fig(fig, height):
    fig.update_layout(height=height, font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=INK), plot_bgcolor="rgba(255,255,255,0)",
                      paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=20, t=50, b=10), hoverlabel=dict(bgcolor="white", font_size=12))
    fig.update_xaxes(gridcolor="#F3E4D8", zerolinecolor="#E9D5C5")
    fig.update_yaxes(gridcolor="#F3E4D8", zerolinecolor="#E9D5C5")
    return fig


# ------------------------------------------------------------------ login / sign-up screen
def render_login():
    left, right = st.columns([1.1, 1], gap="large", vertical_alignment="center")
    with left:
        st.markdown(f'<div class="logo-pill">{ic("logo", 24)}<span><b>NEXORA</b> TEAM</span></div>'
                    f'<div class="login-h">Decision<br>Support System</div>'
                    f'<div class="login-sub">Turn a business problem into a clear, explained decision with a weighted Decision Matrix '
                    f'and a Decision Tree. Sign in with your company email, or jump straight in as a guest.</div>'
                    f'{HERO_SVG}', unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            mode = st.segmented_control("Account", ["Sign in", "Create account"], default="Sign in", key="auth_mode",
                                        label_visibility="collapsed") or "Sign in"
            if mode == "Sign in":
                st.markdown(f'<div class="login-card-h">{ic("lock", 28)} Welcome back</div><div class="hint">Sign in to open your workspace.</div>', unsafe_allow_html=True)
                with st.form("login_form", border=False):
                    email = st.text_input("Email", placeholder="name@company.com")
                    pw = st.text_input("Password", type="password", placeholder="Your password")
                    go_in = st.form_submit_button("Sign in", type="primary", **STRETCH)
                if go_in:
                    user, err = auth.check_login(email, pw)
                    if err:
                        st.error(err)
                    else:
                        st.session_state.user = user
                        st.session_state.company = user["company"]
                        st.rerun()
            else:
                st.markdown(f'<div class="login-card-h">{ic("building", 28)} Create a company account</div><div class="hint">Use your company email - it takes a few seconds.</div>', unsafe_allow_html=True)
                with st.form("signup_form", border=False):
                    comp = st.text_input("Company name", placeholder="e.g. Golden Wheat Bakeries")
                    email = st.text_input("Company email", placeholder="name@company.com")
                    pw = st.text_input("Password", type="password", placeholder=f"At least {auth.MIN_PASSWORD} characters")
                    pw2 = st.text_input("Confirm password", type="password", placeholder="Repeat the password")
                    go_up = st.form_submit_button("Create account", type="primary", **STRETCH)
                if go_up:
                    if pw != pw2:
                        st.error("The two passwords do not match.")
                    else:
                        user, err = auth.create_user(comp, email, pw)
                        if err:
                            st.error(err)
                        else:
                            st.session_state.user = user
                            st.session_state.company = user["company"]
                            st.rerun()
            st.markdown('<div class="hint" style="text-align:center;margin:6px 0 2px">or</div>', unsafe_allow_html=True)
            if st.button("Continue as guest", key="guest_btn", **STRETCH):
                st.session_state.user = {"email": None, "company": "", "guest": True}
                st.rerun()
            st.caption("Guest sessions are not tied to an account.")
    st.markdown(f'<div class="foot">{TEAM} • DSS Project 2026-2027</div>', unsafe_allow_html=True)


if "user" not in st.session_state:
    render_login()
    st.stop()
user = st.session_state.user


# ------------------------------------------------------------------ session state
def blank_matrix():
    return (pd.DataFrame({"Criterion": pd.Series(dtype="object"), "Weight": pd.Series(dtype="float")}),
            pd.DataFrame({"Alternative": pd.Series(dtype="object")}))


def blank_tree():
    return (pd.DataFrame({"Option": pd.Series(dtype="object"), "Cost": pd.Series(dtype="float")}),
            pd.DataFrame({"Option": pd.Series(dtype="object"), "Outcome": pd.Series(dtype="object"),
                          "Probability": pd.Series(dtype="float"), "Payoff": pd.Series(dtype="float")}))


def load_matrix(name, quiet=False):
    crit, sc = blank_matrix() if name == BLANK else matrix_frames(name)
    st.session_state.mx_crit_base, st.session_state.mx_scores_live = crit, sc
    st.session_state.mx_cache = {}
    st.session_state.mx_slot = None
    st.session_state.mx_ver += 1
    st.session_state.mx_name = name
    if not quiet:
        st.toast(f"Loaded: {name}", icon=":material/check_circle:")


def load_tree(name, quiet=False):
    opts, outs = blank_tree() if name == BLANK else tree_frames(name)
    st.session_state.tr_opt_base, st.session_state.tr_out_live = opts, outs
    st.session_state.tr_opt_live = opts
    st.session_state.tr_prev_names = list(opts["Option"])
    st.session_state.tr_removed_outs = pd.DataFrame(columns=["Option", "Outcome", "Probability", "Payoff"])
    st.session_state.tr_cache = {}
    st.session_state.tr_slot = None
    st.session_state.tr_ver += 1
    st.session_state.tr_name = name
    if name != BLANK:
        st.session_state.currency = TREE_PRESETS[name]["currency"]
    if not quiet:
        st.toast(f"Loaded: {name}", icon=":material/check_circle:")


def load_case_study():
    """Quick start: the team's bakery case (both techniques + its problem text)."""
    load_matrix(DEFAULT, True)
    load_tree(DEFAULT, True)
    st.session_state.mx_pick = st.session_state.tr_pick = DEFAULT
    st.session_state.problem, st.session_state.goal = CASE_PROBLEM, CASE_GOAL
    if not st.session_state.get("company", "").strip():
        st.session_state.company = CASE_NAME
    st.toast("Loaded the bakery case study", icon=":material/check_circle:")


def clear_everything():
    load_matrix(BLANK, True)
    load_tree(BLANK, True)
    st.session_state.mx_pick = st.session_state.tr_pick = BLANK
    st.session_state.problem = st.session_state.goal = ""
    st.session_state.base_cache = {}
    st.session_state.mx_cache = {}
    st.session_state.tr_cache = {}
    st.session_state.mx_slot = None
    st.session_state.tr_slot = None
    st.toast("Everything is empty - enter your own problem", icon=":material/check_circle:")


def sign_out():
    st.session_state.clear()


if "mx_ver" not in st.session_state:
    st.session_state.update(
        mx_ver=0, tr_ver=0, base_cache={}, mx_cache={}, tr_cache={},
        mx_slot=None, tr_slot=None, tr_prev_names=[],
        tr_removed_outs=pd.DataFrame(columns=["Option", "Outcome", "Probability", "Payoff"]),
        currency=DEFAULT_CURRENCY, company=st.session_state.get("company", ""), problem="", goal="",
    )
    load_matrix(BLANK, True)  # the default is EMPTY: the user enters the problem
    load_tree(BLANK, True)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown(f'<div class="brand"><div class="lg">{ic("logo", 30)}</div><div><b>{TEAM}</b>'
                f'<span class="s">DSS Studio</span></div></div>', unsafe_allow_html=True)
    team = TEAM
    cur = st.text_input("Currency symbol", key="currency")
    max_score = st.number_input("Max score in the matrix (1..N)", 1.0, 100.0, 5.0, 1.0, key="max_score",
                                help="The lecture uses a 1-5 scale (for cost-type criteria: cheaper = higher score).")
    st.divider()
    st.markdown("**Quick guide**")
    st.markdown("".join(f'<div class="guide"><i>{i}</i><span>{t}</span></div>' for i, t in enumerate(
        ["Define the problem", "Type your own data, or load an example", "Choose how ties are broken", "Read results & recommendation"], 1)),
        unsafe_allow_html=True)
    st.caption("Try the **Tie demo** examples in tab B to see tie-breaking live.")
    st.divider()
    st.markdown(f'<div class="acct">{ic("user", 22)}<span>{esc(user["email"]) if user.get("email") else "Guest session"}</span></div>', unsafe_allow_html=True)
    st.button("Sign out", on_click=sign_out, **STRETCH)

hero_slot = st.empty()
tabA, tabB, tabC, tabD = st.tabs(["A. Problem", "B. Data Input", "C. Techniques", "D. Results"])

# ================================================================== B. DATA INPUT
with tabB:
    b_hint = st.empty()
    st.markdown('<span class="hint">Edit any table (use the <b>+</b> row to add, select a row and press Delete to remove) or load a ready example. Everything recalculates instantly.</span>', unsafe_allow_html=True)
    # ---------------------------------------------------------- Matrix
    with st.container(border=True):
        st.markdown('<div class="sec"><span class="num">1</span>Decision Matrix <span class="tag">Certainty</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        mx_options = [BLANK] + list(MATRIX_PRESETS)
        pick = c1.selectbox("Load an example", mx_options, key="mx_pick", index=mx_options.index(st.session_state.mx_name))
        c2.button("Load example", key="mx_load", on_click=load_matrix, args=(pick,), type="primary", **STRETCH)

        cl, cr = st.columns([1, 3])
        with cl:
            st.markdown("**Criteria & weights**")
            crit_ed = st.data_editor(st.session_state.mx_crit_base, num_rows="dynamic", hide_index=True, key=f"mx_crit_{st.session_state.mx_ver}",
                                     column_config={"Criterion": st.column_config.TextColumn(required=True),
                                                    "Weight": st.column_config.NumberColumn(min_value=0.0, format="%g")}, **STRETCH)
            crit = clean_names(crit_ed, "Criterion")
        crit_names = list(crit["Criterion"])
        with cr:
            st.markdown(f"**Scores of each alternative** (0 - {max_score:g}, higher = better)")
            if len(set(crit_names)) != len(crit_names):
                st.error("Criterion names must be unique.")
                scores_ed = None
            else:
                k = f"mx_scores_{st.session_state.mx_ver}_{sig(crit_names)}"
                mx_base = base_for("mx_cache", "mx_slot", k, lambda: sync_scores(st.session_state.mx_scores_live, crit_names))
                cfg = {"Alternative": st.column_config.TextColumn(required=True)}
                cfg.update({c: st.column_config.NumberColumn(min_value=0.0, max_value=float(max_score), format="%g") for c in crit_names})
                scores_ed = st.data_editor(mx_base, num_rows="dynamic", hide_index=True, key=k, column_config=cfg, **STRETCH)
                st.session_state.mx_scores_live = scores_ed

        st.markdown("**If two alternatives tie on the total score**")
        mx_labels = {"Auto - heaviest criterion first": AUTO, "Off - only report the tie": NONE}
        mx_labels.update({f"By criterion: {c}": c for c in crit_names})
        mx_choice = st.selectbox("Tie-break rule", list(mx_labels), key=f"mx_tie_{st.session_state.mx_ver}",
                                 help="The tied alternative with the higher score on the chosen criterion wins. If still tied, the next heaviest criterion is checked.")
        mx_rule = mx_labels[mx_choice]

    # ---------------------------------------------------------- Tree
    with st.container(border=True):
        st.markdown('<div class="sec"><span class="num">2</span>Decision Tree <span class="tag b">Risk</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        tr_options = [BLANK] + list(TREE_PRESETS)
        pick_t = c1.selectbox("Load an example", tr_options, key="tr_pick", index=tr_options.index(st.session_state.tr_name))
        c2.button("Load example", key="tr_load", on_click=load_tree, args=(pick_t,), type="primary", **STRETCH)

        cl, cr = st.columns([1, 2])
        with cl:
            st.markdown("**Options & their cost**")
            opt_ed = st.data_editor(st.session_state.tr_opt_base, num_rows="dynamic", hide_index=True, key=f"tr_opt_{st.session_state.tr_ver}",
                                    column_config={"Option": st.column_config.TextColumn(required=True),
                                                   "Cost": st.column_config.NumberColumn(min_value=0.0, format="%.0f")}, **STRETCH)
            opts = clean_names(opt_ed, "Option")
            opt_names = list(opts["Option"])
            prev = list(st.session_state.get("tr_prev_names", []))
            unique_now = len(set(opt_names)) == len(opt_names)
            unique_prev = len(set(prev)) == len(prev)

            def _build_tree_base():
                base = st.session_state.tr_out_live.copy()
                removed = st.session_state.get("tr_removed_outs", pd.DataFrame(columns=["Option", "Outcome", "Probability", "Payoff"]))
                if unique_prev and prev and len(prev) == len(opt_names) and prev != opt_names:
                    base["Option"] = base["Option"].replace(dict(zip(prev, opt_names)))
                elif unique_prev and prev and len(opt_names) < len(prev):
                    kept_set = set(opt_names)
                    orphan_mask = base["Option"].notna() & (~base["Option"].isin(kept_set))
                    orphans = base[orphan_mask]
                    if len(orphans):
                        st.session_state.tr_removed_outs = pd.concat([removed, orphans], ignore_index=True)
                        st.toast(f"Removed {len(orphans)} outcome row(s) for deleted option(s).", icon=":material/info:")
                    base = base[~orphan_mask].reset_index(drop=True)
                if len(removed) and opt_names:
                    restorable = removed[removed["Option"].isin(set(opt_names))]
                    if len(restorable):
                        base = pd.concat([base, restorable], ignore_index=True)
                        st.session_state.tr_removed_outs = removed[~removed["Option"].isin(set(opt_names))].reset_index(drop=True)
                return base

        with cr:
            st.markdown("**Chance outcomes** (an option's probabilities must add up to 1; no rows = no chance event, e.g. *Do nothing*)")
            if not unique_now:
                st.error("Option names must be unique.")
                outs_ed = None
            else:
                k = f"tr_out_{st.session_state.tr_ver}_{sig(opt_names)}"
                tr_base = base_for("tr_cache", "tr_slot", k, _build_tree_base)
                outs_ed = st.data_editor(
                    tr_base, num_rows="dynamic", hide_index=True, key=k,
                    column_config={"Option": st.column_config.SelectboxColumn(options=opt_names, required=True),
                                   "Outcome": st.column_config.TextColumn(),
                                   "Probability": st.column_config.NumberColumn(min_value=0.0, max_value=1.0, step=0.05, format="%.3f"),
                                   "Payoff": st.column_config.NumberColumn(format="%.0f")}, **STRETCH)
                st.session_state.tr_out_live = outs_ed
                st.session_state.tr_prev_names = opt_names

        st.markdown("**If two options tie on the net gain**")
        tr_labels = {"Auto - lowest risk, then worst case, then cost": AUTO, "Off - only report the tie": NONE}
        tr_labels.update({k_: k_ for k_ in TREE_TIE_RULES})
        tr_choice = st.selectbox("Tie-break rule ", list(tr_labels), key=f"tr_tie_{st.session_state.tr_ver}",
                                 help="Risk = standard deviation of the payoff. Worst/best case = lowest/highest payoff minus cost.")
        tr_rule = tr_labels[tr_choice]

# ------------------------------------------------------------------ calculations
mx_res = tr_res = None
mx_err, tr_err = [], []
if scores_ed is not None and len(crit):
    sc = clean_names(scores_ed, "Alternative").set_index("Alternative")
    w = pd.Series(crit["Weight"].values, index=crit["Criterion"])
    mx_err = validate_matrix(w, sc[crit_names], max_score)
    if not mx_err:
        mx_res = decision_matrix(w, sc[crit_names], mx_rule, max_score)
elif scores_ed is None:
    mx_err = ["Fix the criteria names first."]
else:
    mx_err = ["Add at least 1 criterion."]

if outs_ed is None:
    tr_err = ["Fix the option names first."]
elif not len(opts):
    tr_err = ["Add at least 1 option."]
else:
    outs = outs_ed.dropna(how="all")
    outs = outs[outs["Option"].notna()].reset_index(drop=True)
    tr_err = validate_tree(opts, outs)
    if not tr_err:
        tr_res = decision_tree(opts, outs, tr_rule)

nothing_yet = not len(crit) and not len(opts)  # the user has not entered any data yet
if nothing_yet:
    b_hint.markdown(empty_card("Start here: type your own data or load an example",
                               "Add criteria and alternatives in the Decision Matrix, and options with their outcomes in the Decision Tree - "
                               "or pick a ready example from the lists below and press <b>Load example</b>.", "bulb"), unsafe_allow_html=True)

# ------------------------------------------------------------------ hero + stepper
def pill(txt, ok):
    return f'<span class="pill {"ok" if ok else "bad"}">{TICK if ok else XMARK} {txt}</span>'


same = mx_res is not None and {a.lower() for a in mx_res["total"].index} == {a.lower() for a in opt_names}
both = mx_res is not None and tr_res is not None
TIE_PILL = f'<span class="pill">{ic("scale", 16)} Tie handled</span>'
ties = bool(mx_res and mx_res["tie"]["tied"]) or bool(tr_res and tr_res["tie"]["tied"])
problem_ok = bool(str(st.session_state.problem).strip())
steps = [("A", "Problem", "Defined" if problem_ok else "Enter your problem", "done" if problem_ok else "warn"),
         ("B", "Data", "Valid" if both else ("Waiting for data" if nothing_yet else "Needs fixing"), "done" if both else "warn"),
         ("C", "Techniques", "Calculated" if both else "Waiting", "done" if both else "warn"),
         ("D", "Decision", ("Tie handled" if ties else "Ready") if both else "Waiting", "done" if both else "warn")]
step_html = "".join(f'<div class="step {c}" style="animation-delay:{i * .08}s"><div class="dot">{TICK if c == "done" else "!"}</div>'
                    f'<div><div class="t">{t}</div><div class="s">{s}</div></div></div>' for i, (_, t, s, c) in enumerate(steps))
company_txt = str(st.session_state.company).strip()
who = f"<b>{esc(team)}</b>" + (f" &nbsp;•&nbsp; {esc(company_txt)}" if company_txt else "") + " &nbsp;•&nbsp; From business problem to intelligent decision"
hero_slot.markdown(
    f'<div class="topbar"><div class="logo-pill">{ic("logo", 24)}<span><b>NEXORA</b> TEAM</span></div>'
    f'<div class="user-chip">{ic("user", 22)}<span class="tx">{esc(user["email"]) if user.get("email") else "Guest"}</span></div></div>'
    f'<div class="hero"><div><div class="eyebrow">{ic("target", 22)} Smart decisions, simple steps</div><h1>Decision<br>Support System</h1><p>{who}</p>'
    f'{pill("Decision Matrix", mx_res is not None)}{pill("Decision Tree", tr_res is not None)}{pill("Same alternatives", same)}'
    f'{TIE_PILL if ties else ""}</div><div>{HERO_SVG}</div></div><div class="stepper">{step_html}</div>', unsafe_allow_html=True)

# ================================================================== A. PROBLEM
with tabA:
    with st.container(border=True):
        st.markdown(f'<div class="sec"><span class="num">A</span>Describe your problem</div>', unsafe_allow_html=True)
        st.markdown('<span class="hint">Write the problem you want to decide on. Then add your criteria and options in tab <b>B</b> - '
                    'or start from a ready example.</span>', unsafe_allow_html=True)
        st.write("")
        qa, qb, qc = st.columns([1.25, 1, 2.6], vertical_alignment="center")
        qa.button("Load the case study", key="case_btn", on_click=load_case_study, type="primary", **STRETCH)
        qb.button("Clear everything", key="clear_btn", on_click=clear_everything, **STRETCH)
        qc.markdown('<span class="hint">More ready problems (lecture exercises, tie demos) are in tab B under <i>Load an example</i>.</span>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.3, 1])
    with c1:
        with st.container(border=True):
            st.markdown(f'<div class="sec">{ic("problem", 30)}Problem details</div>', unsafe_allow_html=True)
            st.text_input("Company", key="company", placeholder="Your company name")
            st.text_area("Business problem", key="problem", height=130,
                         placeholder="Describe the decision you need to make - what is the situation, what are the options, and what matters most?")
            st.text_input("Decision goal", key="goal", placeholder="What should the best decision achieve?")
    with c2:
        none = '<span class="none">nothing yet - add them in tab B</span>'
        mx_chips = "".join(f'<span class="chip">{esc(a)}</span>' for a in (mx_res["total"].index if mx_res else [])) or none
        tr_chips = "".join(f'<span class="chip c2">{esc(a)}</span>' for a in opt_names) or none
        cr_chips = "".join(f'<span class="chip">{esc(c)} (w={wv:g})</span>' for c, wv in zip(crit["Criterion"], crit["Weight"])) or none
        st.markdown(f'<div class="card"><h4>{ic("data", 24)} Alternatives - Decision Matrix</h4>{mx_chips}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><h4>{ic("tree", 24)} Alternatives - Decision Tree</h4>{tr_chips}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><h4>{ic("target", 24)} Decision criteria</h4>{cr_chips}</div>', unsafe_allow_html=True)
    if same:
        st.success("Both techniques evaluate the same alternatives - they solve the same business problem.")
    elif not nothing_yet:
        st.warning("The alternatives of the two techniques differ. Use the same alternative names in both tables so both solve the same problem.")
    st.info("**Why two techniques?**  The Decision Matrix compares options on several weighted criteria (decision under *certainty*). The Decision Tree evaluates the money side using probabilities (decision under *risk*).")

# ================================================================== C. TECHNIQUES
with tabC:
    if nothing_yet:
        st.markdown(empty_card("Nothing to calculate yet", "Enter your data in tab <b>B</b> (or load an example) and the calculations will appear here.", "tech"), unsafe_allow_html=True)
    t1, t2 = st.tabs(["Technique 1 • Decision Matrix", "Technique 2 • Decision Tree"])
    with t1:
        if mx_err:
            for e in ([] if nothing_yet else mx_err):
                st.error(e)
        else:
            win = mx_res["winner"]
            k1, k2, k3 = st.columns(3)
            with k1: kpi("Winner", esc(win), "highest weighted score", GREEN)
            with k2: kpi("Total score", f"{mx_res['total'][win]:g}", f"max possible {mx_res['max_possible']:g}")
            with k3:
                r = mx_res["ranking"]
                kpi("Lead over runner-up", f"{(r.iloc[0] - r.iloc[1]):g} pts" if len(r) > 1 else "-", esc(r.index[1]) if len(r) > 1 else "", AMBER)
            tie_box(mx_res, "total score")
            st.markdown("**Weighted score = Σ ( criterion weight × score )** - the highest total wins.")
            tbl = mx_res["weighted"].copy()
            tbl["TOTAL"] = mx_res["total"]
            st.dataframe(tbl.style.apply(highlight_winner(win, mx_res["tie"]["tied"]), axis=1).format("{:g}"), **STRETCH)
            with st.expander("Show every calculation (score × weight)"):
                for a, line in mx_res["steps"].items():
                    st.code(f"{a}:  {line}", language=None)
            order = mx_res["ranking"].index[::-1]
            fig = go.Figure()
            for i, c in enumerate(crit_names):
                fig.add_bar(y=list(order), x=mx_res["weighted"].loc[order, c], name=c, orientation="h", marker_color=PALETTE[i % len(PALETTE)],
                            hovertemplate="%{y}<br>" + c + ": %{x:g}<extra></extra>")
            for a in order:
                fig.add_annotation(y=a, x=mx_res["total"][a], text=f"<b>{mx_res['total'][a]:g}</b>", showarrow=False, xanchor="left", xshift=6)
            fig.update_layout(barmode="stack", title="Weighted contribution of each criterion", legend=dict(orientation="h", y=-0.2), xaxis_title="Weighted score")
            st.plotly_chart(style_fig(fig, 140 + 70 * len(order)), **STRETCH)

    with t2:
        if tr_err:
            for e in ([] if nothing_yet else tr_err):
                st.error(e)
        else:
            win = tr_res["winner"]
            tb = tr_res["table"]
            k1, k2, k3 = st.columns(3)
            with k1: kpi("Best option", esc(win), "highest net gain", GREEN)
            with k2: kpi("Net gain", money(tb.loc[win, "Net gain"], cur), f"EV {money(tb.loc[win, 'EV'], cur)} − cost {money(tb.loc[win, 'Cost'], cur)}")
            with k3: kpi("Risk (std. dev.)", money(tb.loc[win, "Risk"], cur), f"worst case {money(tb.loc[win, 'Worst-case net'], cur)}", AMBER)
            tie_box(tr_res, "net gain")
            st.markdown("**EV = Σ (probability × payoff)**  |  **Net gain = EV − Cost**  |  roll back from right to left and choose the highest net gain.")
            show = tb.copy()
            for col in show.columns:
                show[col] = show[col].map(lambda v: money(v, cur))
            st.dataframe(show.style.apply(highlight_winner(win, tr_res["tie"]["tied"]), axis=1), **STRETCH)
            with st.expander("Show every calculation (EV and net gain)"):
                for a, line in tr_res["steps"].items():
                    st.code(f"{a}\n{line}", language=None)

            leaves, ypos, row = [], {}, 0
            for o in opt_names:
                sub = outs[outs["Option"] == o]
                items = list(sub.itertuples()) if len(sub) else [None]
                ys = []
                for it in items:
                    ys.append(-row); leaves.append((o, it, -row)); row += 1
                ypos[o] = sum(ys) / len(ys)
            y_root = sum(ypos.values()) / len(ypos)
            fig = go.Figure()
            tied = tr_res["tie"]["tied"]
            TIE_MARK = " ⚖"
            for o in opt_names:
                good = o == win
                col, dash = (GREEN, "solid") if good else (GREY, "dash")
                fig.add_trace(go.Scatter(x=[0, 1], y=[y_root, ypos[o]], mode="lines", line=dict(color=col, width=3.5 if good else 2, dash=dash), hoverinfo="skip", showlegend=False))
                fig.add_annotation(x=0.5, y=(y_root + ypos[o]) / 2, text=f"<b>{esc(o)}</b><br>cost {money(tb.loc[o, 'Cost'], cur)}", showarrow=False, bgcolor="white", font=dict(size=11, color=col if good else "#5E524B"))
                fig.add_annotation(x=1, y=ypos[o], yshift=24, text=f"EV {money(tb.loc[o, 'EV'], cur)}<br><b>Net {money(tb.loc[o, 'Net gain'], cur)}{TIE_MARK if o in tied else ''}</b>",
                                   showarrow=False, font=dict(size=11, color=GREEN if good else "#3F3A36"))
            for o, it, y in leaves:
                if it is None:
                    continue
                fig.add_trace(go.Scatter(x=[1, 2], y=[ypos[o], y], mode="lines", line=dict(color=GREEN if o == win else GREY, width=2, dash="solid" if o == win else "dash"), hoverinfo="skip", showlegend=False))
                fig.add_annotation(x=1.5, y=(ypos[o] + y) / 2, text=f"p = {it.Probability:g}", showarrow=False, bgcolor="white", font=dict(size=10))
                fig.add_annotation(x=2.03, y=y, text=f"{esc(it.Outcome)}: <b>{money(it.Payoff, cur)}</b>", showarrow=False, xanchor="left", font=dict(size=11))
            fig.add_trace(go.Scatter(x=[0], y=[y_root], mode="markers", marker=dict(symbol="square", size=24, color=INK), hovertext="Decision", showlegend=False))
            chance = [o for o in opt_names if len(outs[outs["Option"] == o])]
            fig.add_trace(go.Scatter(x=[1] * len(chance), y=[ypos[o] for o in chance], mode="markers", marker=dict(symbol="circle", size=21, color=AMBER, line=dict(color="white", width=2)), hovertext=chance, showlegend=False))
            plain = [o for o in opt_names if o not in chance]
            fig.add_trace(go.Scatter(x=[1] * len(plain), y=[ypos[o] for o in plain], mode="markers", marker=dict(symbol="diamond", size=17, color=GREY), hovertext=plain, showlegend=False))
            fig.update_xaxes(visible=False, range=[-0.1, 3.0]); fig.update_yaxes(visible=False)
            fig.update_layout(title="Decision tree  (■ decision   ● chance event   green = chosen, dashed = pruned)")
            st.plotly_chart(style_fig(fig, 170 + 85 * max(len(leaves), 3)), **STRETCH)

            nets = tb["Net gain"].sort_values()
            fb = go.Figure(go.Bar(x=nets.values, y=nets.index, orientation="h", marker_color=[GREEN if i == win else GREY for i in nets.index],
                                  text=[money(v, cur) for v in nets.values], textposition="auto"))
            fb.update_layout(title="Net gain of each option")
            st.plotly_chart(style_fig(fb, 130 + 60 * len(nets)), **STRETCH)

# ================================================================== D. RESULTS
with tabD:
    if not both:
        if nothing_yet:
            st.markdown(empty_card("No recommendation yet", "Enter your problem and data (tabs <b>A</b> and <b>B</b>) or load an example - the final recommendation will appear here.", "result"), unsafe_allow_html=True)
        else:
            st.warning("Both techniques need valid data to show the final recommendation. Check tabs B and C.")
    else:
        mw, tw = mx_res["winner"], tr_res["winner"]
        agree = mw.strip().lower() == tw.strip().lower()
        k1, k2, k3 = st.columns(3)
        with k1: kpi("Decision Matrix winner", esc(mw), f"{mx_res['total'][mw]:g} points")
        with k2: kpi("Decision Tree winner", esc(tw), f"net gain {money(tr_res['ranking'][tw], cur)}", INK)
        with k3: kpi("Do the techniques agree?", "Yes" if agree else "No", "robust decision" if agree else "review the inputs", GREEN if agree else AMBER)
        st.write("")

        common = [a for a in mx_res["total"].index if a.lower() in {o.lower() for o in opt_names}]
        tmap = {o.lower(): o for o in opt_names}
        final = None
        if agree:
            final = mw
            box = f'<div class="reco"><h2>{ic("check", 34)} Final recommendation: {esc(final)}</h2>Both techniques independently select the same option, so the decision is robust.</div>'
        elif common:
            mr = mx_res["ranking"].loc[[a for a in mx_res["ranking"].index if a in common]].rank(ascending=False)
            trr = pd.Series({a: tr_res["ranking"][tmap[a.lower()]] for a in common}).rank(ascending=False)
            comb = (mr + trr) / 2
            best = comb[comb == comb.min()].index.tolist()
            final = best[0] if len(best) == 1 else max(best, key=lambda a: tr_res["ranking"][tmap[a.lower()]])
            box = (f'<div class="warnbox"><h2>{ic("warn", 34)} The techniques disagree</h2>Matrix prefers <b>{esc(mw)}</b>, Tree prefers <b>{esc(tw)}</b>. '
                   f'The combined average rank suggests <b>{esc(final)}</b>. Review the weights / probabilities, or decide which view matters more.</div>')
        else:
            box = f'<div class="warnbox"><h2>{ic("warn", 34)} No common alternatives</h2>Use the same alternative names in both techniques.</div>'
        st.markdown(box, unsafe_allow_html=True)
        if mx_res["tie"]["tied"] or tr_res["tie"]["tied"]:
            st.write("")
            if mx_res["tie"]["tied"]:
                tie_box(mx_res, "matrix total score")
            if tr_res["tie"]["tied"]:
                tie_box(tr_res, "tree net gain")

        st.markdown(f'#### {ic("bulb", 28)} Explanation of the recommended decision', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><b>Decision Matrix:</b> {explain_matrix(mx_res, w)}<br><br><b>Decision Tree:</b> {explain_tree(tr_res, cur)}</div>'.replace("**", ""), unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Ranking - Decision Matrix")
            rank_rows(mx_res["ranking"], lambda v: f"{v:g} pts", mw, mx_res["tie"]["tied"])
        with c2:
            st.markdown("#### Ranking - Decision Tree")
            rank_rows(tr_res["ranking"], lambda v: money(v, cur), tw, tr_res["tie"]["tied"])

        st.markdown("#### Comparison between the two techniques")
        comp = pd.DataFrame({
            "": ["Type of decision", "Input needed", "Formula", "Tie-break used", "Strength", "Limitation", "Winner here"],
            "Decision Matrix": ["Certainty", "Weights + scores", "Σ weight × score", mx_choice, "Many criteria, even non-financial", "Scores & weights are subjective", mw],
            "Decision Tree": ["Risk (known probabilities)", "Cost, probabilities, payoffs", "EV = Σ p × payoff ; Net = EV − cost", tr_choice.strip(), "Uses probabilities and money explicitly", "Probabilities are estimates; money only", tw],
        }).set_index("")
        st.dataframe(comp, **STRETCH)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as xw:
            wt = mx_res["weighted"].copy(); wt["TOTAL"] = mx_res["total"]
            wt.to_excel(xw, sheet_name="Decision Matrix")
            tr_res["table"].to_excel(xw, sheet_name="Decision Tree")
            pd.DataFrame({"Technique": ["Decision Matrix", "Decision Tree", "Final recommendation"], "Result": [mw, tw, final or "n/a"]}).to_excel(xw, sheet_name="Summary", index=False)
        st.download_button("Download results (Excel)", buf.getvalue(), file_name="dss_results.xlsx", type="primary",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.caption("Limitations: scores, weights and probabilities are estimates; the matrix is a static snapshot and the tree compares expected values, not the worst case.")

st.markdown(f'<div class="foot">{TEAM} • DSS Project 2026-2027 • Decision Matrix + Decision Tree • built with Streamlit</div>', unsafe_allow_html=True)