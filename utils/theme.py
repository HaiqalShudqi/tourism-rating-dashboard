"""Tema 'Modern Purple Analytics' — CSS Streamlit + template Plotly."""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from . import config as C

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {{ font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; }}
.stApp {{ background: {C.BG}; color: {C.INK}; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3, h4 {{ color: {C.DEEP}; letter-spacing: -0.01em; }}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, #FFFFFF 0%, {C.LAVENDER} 100%);
  border-right: 1px solid {C.GRID}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1rem; }}
.brand {{ background: linear-gradient(135deg, {C.DEEP} 0%, {C.PRIMARY} 70%, {C.SOFT} 130%);
  color: #fff; border-radius: 18px; padding: 16px 16px 14px; margin-bottom: 14px;
  box-shadow: 0 8px 20px rgba(69,32,128,.25); }}
.brand .b-top {{ font-size: 11px; letter-spacing: .12em; text-transform: uppercase; opacity: .8; }}
.brand .b-title {{ font-size: 15px; font-weight: 700; line-height: 1.3; margin-top: 4px; }}
.side-label {{ font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: {C.MUTED};
  font-weight: 700; margin: 14px 0 6px; }}
/* navigasi radio → pill (selector untuk Streamlit baru & lama) */
section[data-testid="stSidebar"] [data-testid="stRadioGroup"], section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: 2px; }}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div {{ width: 100%; margin: 0; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] {{
  display: flex; background: transparent; border-radius: 12px; padding: 6px 12px; width: 100%; box-sizing: border-box; margin: 0;
  transition: all .18s ease; cursor: pointer; border: 1px solid transparent; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover {{
  background: #fff; border-color: {C.GRID}; transform: translateX(3px); }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] {{
  background: linear-gradient(90deg, {C.PRIMARY}, {C.SOFT}); box-shadow: 0 6px 14px rgba(108,63,197,.28); transform: none; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] p {{ color: #fff !important; font-weight: 700; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] p {{ font-size: 14.5px; font-weight: 500; color: {C.INK}; }}
/* filter sidebar lebih ringkas */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{ max-height: 112px; overflow-y: auto; border-radius: 12px; }}
section[data-testid="stSidebar"] span[data-baseweb="tag"] {{ font-size: 12px; padding: 0 4px; margin: 2px; }}

/* ---------- Hero ---------- */
.hero {{ background: linear-gradient(120deg, {C.DEEP} 0%, {C.PRIMARY} 62%, {C.SOFT} 130%);
  border-radius: 24px; padding: 28px 32px; color: #fff; margin-bottom: 20px; position: relative; overflow: hidden;
  box-shadow: 0 14px 34px rgba(69,32,128,.25); }}
.hero:after {{ content: ""; position: absolute; right: -60px; top: -60px; width: 240px; height: 240px;
  border-radius: 50%; background: rgba(255,255,255,.10); }}
.hero:before {{ content: ""; position: absolute; right: 90px; bottom: -90px; width: 200px; height: 200px;
  border-radius: 50%; background: rgba(255,255,255,.07); }}
.hero .eyebrow {{ font-size: 12px; letter-spacing: .14em; text-transform: uppercase; opacity: .85; font-weight: 600; }}
.hero h1 {{ color: #fff; font-size: 26px; line-height: 1.3; margin: 6px 0 8px; font-weight: 800; max-width: 900px; }}
.hero p {{ margin: 0; opacity: .92; font-size: 14.5px; max-width: 820px; line-height: 1.6; }}
.page-head {{ display: flex; align-items: center; gap: 14px; margin-bottom: 6px; }}
.page-head .ico {{ width: 48px; height: 48px; border-radius: 14px; display: grid; place-items: center; font-size: 24px;
  background: linear-gradient(135deg, {C.LAVENDER}, #fff); border: 1px solid {C.GRID}; box-shadow: 0 4px 12px rgba(108,63,197,.12); }}
.page-head h1 {{ margin: 0; font-size: 26px; font-weight: 800; }}
.page-sub {{ color: {C.MUTED}; font-size: 14.5px; margin: 0 0 18px 62px; line-height: 1.55; }}

/* ---------- KPI ---------- */
.kpi {{ background: #fff; border: 1px solid {C.GRID}; border-radius: 18px; padding: 16px 16px 14px;
  display: flex; gap: 12px; align-items: flex-start; height: 100%; min-height: 104px;
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }}
.kpi:hover {{ transform: translateY(-4px); box-shadow: 0 12px 26px rgba(108,63,197,.18); border-color: {C.SOFT}; }}
.kpi .ic {{ flex: 0 0 42px; height: 42px; border-radius: 12px; display: grid; place-items: center; font-size: 20px;
  background: {C.LAVENDER}; }}
.kpi .lb {{ font-size: 12px; color: {C.MUTED}; font-weight: 600; text-transform: uppercase; letter-spacing: .05em; }}
.kpi .vl {{ font-size: 22px; word-break: break-word; font-weight: 800; color: {C.DEEP}; line-height: 1.2; margin-top: 2px; }}
.kpi .sb {{ font-size: 12px; color: {C.MUTED}; margin-top: 2px; line-height: 1.4; }}
.kpi.accent {{ background: linear-gradient(135deg, {C.PRIMARY}, {C.DEEP}); border: none; }}
.kpi.accent .lb, .kpi.accent .sb {{ color: rgba(255,255,255,.82); }}
.kpi.accent .vl {{ color: #fff; }}
.kpi.accent .ic {{ background: rgba(255,255,255,.18); }}

/* ---------- Card / callout / badge ---------- */
.card {{ background: #fff; border: 1px solid {C.GRID}; border-radius: 18px; padding: 18px 20px; margin-bottom: 12px;
  transition: box-shadow .18s ease, transform .18s ease; }}
.card:hover {{ box-shadow: 0 10px 24px rgba(108,63,197,.12); }}
.card h4 {{ margin: 0 0 6px; font-size: 15.5px; }}
.card p, .card li {{ font-size: 14px; line-height: 1.6; color: {C.INK}; }}
.card .tag {{ font-size: 11px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: {C.PRIMARY}; }}
.callout {{ border-left: 5px solid {C.PRIMARY}; background: {C.LAVENDER}; border-radius: 12px; padding: 12px 16px;
  margin: 8px 0 14px; font-size: 14px; line-height: 1.6; }}
.callout.warn {{ border-left-color: {C.AMBER}; background: #FFF7E6; }}
.callout.note {{ border-left-color: {C.ORCHID}; background: #FCEFF7; }}
.badge {{ display: inline-flex; align-items: center; gap: 6px; padding: 3px 11px; border-radius: 999px; font-size: 12.5px;
  font-weight: 700; border: 1.5px solid; white-space: nowrap; }}
.badge.ok {{ color: {C.DEEP}; background: {C.LAVENDER}; border-color: {C.PRIMARY}; }}
.badge.no {{ color: {C.MUTED}; background: #F1F0F5; border-color: #C9C6D6; border-style: dashed; }}
.badge.warn {{ color: #8A5700; background: #FFF4DC; border-color: {C.AMBER}; }}
.chip {{ display: inline-block; background: {C.LAVENDER}; color: {C.DEEP}; border: 1px solid {C.GRID};
  border-radius: 999px; padding: 2px 10px; font-size: 12px; margin: 2px 4px 2px 0; font-weight: 600; }}
.sec-title {{ font-size: 18px; font-weight: 700; color: {C.DEEP}; margin: 22px 0 4px; display: flex; align-items: center; gap: 8px; }}
.sec-sub {{ color: {C.MUTED}; font-size: 13.5px; margin: 0 0 10px; line-height: 1.55; }}
.step {{ text-align: center; background: #fff; border: 1px solid {C.GRID}; border-radius: 16px; padding: 14px 8px; height: 100%;
  transition: all .18s ease; }}
.step:hover {{ background: {C.LAVENDER}; transform: translateY(-3px); }}
.step .n {{ width: 28px; height: 28px; margin: 0 auto 6px; border-radius: 50%; background: {C.PRIMARY}; color: #fff;
  font-weight: 700; display: grid; place-items: center; font-size: 13px; }}
.step .t {{ font-size: 12.5px; font-weight: 600; color: {C.INK}; line-height: 1.35; }}
.finding {{ display: flex; gap: 12px; background: #fff; border: 1px solid {C.GRID}; border-radius: 14px; padding: 12px 14px; margin-bottom: 8px; }}
.finding .n {{ flex: 0 0 28px; height: 28px; border-radius: 8px; background: {C.PRIMARY}; color: #fff; font-weight: 700;
  display: grid; place-items: center; font-size: 13px; }}
.finding div.tx {{ font-size: 14px; line-height: 1.6; }}

/* ---------- Tabs, expander, tabel ---------- */
div[data-baseweb="tab-list"] {{ gap: 6px; border-bottom: 1px solid {C.GRID}; }}
button[data-baseweb="tab"] {{ border-radius: 12px 12px 0 0; padding: 8px 16px; font-weight: 600; color: {C.MUTED}; }}
button[data-baseweb="tab"][aria-selected="true"] {{ color: {C.PRIMARY}; background: {C.LAVENDER}; }}
div[data-baseweb="tab-highlight"] {{ background-color: {C.PRIMARY}; height: 3px; }}
details[data-testid="stExpander"] {{ background: #fff; border: 1px solid {C.GRID}; border-radius: 14px; }}
details[data-testid="stExpander"] summary:hover {{ color: {C.PRIMARY}; }}
div[data-testid="stDataFrame"] {{ border: 1px solid {C.GRID}; border-radius: 14px; overflow: hidden; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 12px; font-weight: 600; border: 1.5px solid {C.PRIMARY};
  color: {C.PRIMARY}; background: #fff; transition: all .15s ease; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ background: {C.PRIMARY}; color: #fff; border-color: {C.PRIMARY};
  box-shadow: 0 6px 14px rgba(108,63,197,.3); }}
div[data-testid="stPlotlyChart"] {{ background: #fff; border: 1px solid {C.GRID}; border-radius: 18px; padding: 8px; }}
</style>
"""


def apply_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    register_plotly_template()


def register_plotly_template() -> None:
    tpl = go.layout.Template()
    tpl.layout = go.Layout(
        font=dict(family="Inter, Segoe UI, sans-serif", color=C.INK, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[C.DEEP, C.SOFT, C.ORCHID, C.PRIMARY, C.TEAL, C.AMBER],
        xaxis=dict(gridcolor=C.GRID, linecolor="#BDB0D0", zerolinecolor=C.GRID, title_standoff=10),
        yaxis=dict(gridcolor=C.GRID, linecolor="#BDB0D0", zerolinecolor=C.GRID, title_standoff=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        hoverlabel=dict(bgcolor="#fff", bordercolor=C.PRIMARY, font=dict(color=C.INK, size=13)),
        margin=dict(l=10, r=10, t=56, b=10),
        title=dict(font=dict(size=16, color=C.DEEP), x=0.01, xanchor="left"),
    )
    pio.templates["purple"] = tpl
    pio.templates.default = "purple"
