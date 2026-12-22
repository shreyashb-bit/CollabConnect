import html
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
import genai_tools as ai

CSV_PATH = Path(__file__).parent / "data" / "processed" / "influencers_clean.csv"
API_URL = "https://api.anthropic.com/v1/messages"

INK, TEAL, CORAL, AMBER, BLUE, SAND = ("#17212B", "#0B6E4F", "#E4572E",
                                       "#F2A900", "#2F5D8C", "#E9E2D3")
TIERS = ["Nano (<10K)", "Micro (10K-100K)", "Mid (100K-500K)",
         "Macro (500K-1M)", "Mega (1M+)"]
TIER_COLORS = dict(zip(TIERS, ["#A9C5B8", "#5FA08A", TEAL, AMBER, CORAL]))

st.set_page_config(page_title="CollabConnect Analytics", page_icon="🧭",
                   layout="wide")

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{font-family: 'Inter', sans-serif;}}
#MainMenu, footer {{visibility: hidden;}}
.block-container {{padding-top: 1.6rem; max-width: 1400px;}}
.eyebrow {{letter-spacing:.22em; font-size:.72rem; font-weight:600; color:{TEAL};}}
.hero {{font-family:'Fraunces',Georgia,serif; font-size:3rem; font-weight:800;
  line-height:1.05; color:{INK}; margin:.2rem 0 .3rem;}}
.hero em {{color:{CORAL}; font-style:normal;}}
.sub {{color:#5B6670; margin-bottom:1.2rem; font-size:1.02rem;}}
.sec {{font-family:'Fraunces',Georgia,serif; font-size:1.45rem; font-weight:600;
  color:{INK}; margin:1.6rem 0 .1rem;}}
.secsub {{color:#6B7580; font-size:.9rem; margin-bottom:.6rem;}}
.kpi {{background:#fff; border:1px solid #E3DACB; border-radius:14px; padding:16px 18px;
  border-top:4px solid {TEAL}; box-shadow:0 2px 10px rgba(23,33,43,.05);}}
.kpi.c2 {{border-top-color:{CORAL};}} .kpi.c3 {{border-top-color:{AMBER};}}
.kpi.c4 {{border-top-color:{BLUE};}}
.kpi .l {{color:#6B7580; font-size:.74rem; text-transform:uppercase; letter-spacing:.09em;}}
.kpi .v {{font-family:'Fraunces',Georgia,serif; font-size:2.1rem; font-weight:800; color:{INK};}}
.kpi .s {{color:{TEAL}; font-size:.8rem; min-height:1.1rem;}}
.icard {{background:#fff; border:1px solid #E3DACB; border-radius:14px; padding:14px 16px;
  height:100%; box-shadow:0 2px 10px rgba(23,33,43,.04); color:{INK}; font-size:.95rem;}}
.icard b {{color:{TEAL};}}
.icard .t {{font-size:.7rem; letter-spacing:.14em; color:{CORAL}; font-weight:700; margin-bottom:4px;}}
.chip {{display:inline-block; padding:3px 11px; margin:2px 6px 8px 0; border-radius:999px;
  background:#E6F0EB; border:1px solid #BBD5C8; color:{TEAL}; font-size:.82rem; font-weight:500;}}
.ccard {{display:flex; gap:14px; align-items:center; background:#fff; border:1px solid #E3DACB;
  border-radius:16px; padding:14px 16px; margin-bottom:12px; box-shadow:0 2px 10px rgba(23,33,43,.05);}}
.ccard .rk {{font-family:'Fraunces',Georgia,serif; font-size:1.6rem; font-weight:800; color:#C9BFAA; width:28px;}}
.ring {{width:62px; height:62px; border-radius:50%; flex:none; position:relative;
  display:flex; align-items:center; justify-content:center;}}
.ring::before {{content:""; position:absolute; inset:7px; background:#fff; border-radius:50%;}}
.ring span {{position:relative; font-weight:700; color:{INK}; font-size:1rem;}}
.cn {{font-weight:700; font-size:1.05rem; color:{INK};}}
.cs {{color:#6B7580; font-size:.82rem;}}
.cstat {{font-size:.88rem; color:{INK}; margin-top:2px;}}
.cw {{font-size:.8rem; color:{TEAL}; margin-top:2px;}}
.pbar {{background:{SAND}; height:9px; border-radius:6px; margin:4px 0 12px;}}
.pbar div {{height:9px; border-radius:6px; background:{TEAL};}}
.plabel {{font-size:.82rem; color:#5B6670; display:flex; justify-content:space-between;}}

/* ---------- motion: cards and charts lift on hover ---------- */
.kpi, .icard, .ccard {{cursor:pointer; will-change:transform;
  transition: transform .28s cubic-bezier(.2,.8,.2,1), box-shadow .28s ease, border-color .28s ease;
  animation: rise .55s ease backwards;}}
.kpi:hover, .icard:hover, .ccard:hover {{transform: translateY(-8px) scale(1.025);
  box-shadow: 0 20px 38px rgba(23,33,43,.20); border-color: {TEAL};}}
.kpi:hover .v {{color: {TEAL};}}
.kpi {{transition-delay:0s;}}
.ring {{transition: transform .35s cubic-bezier(.2,.8,.2,1);}}
.ccard:hover .ring {{transform: rotate(14deg) scale(1.1);}}
.ccard:hover .rk {{color: {CORAL};}}
.pbar div {{transition: width .6s ease;}}
div[data-testid="stPlotlyChart"] {{background:#fff; border:1px solid #E3DACB; border-radius:16px;
  padding:10px 8px 4px; box-shadow:0 2px 10px rgba(23,33,43,.05);
  transition: transform .28s cubic-bezier(.2,.8,.2,1), box-shadow .28s ease, border-color .28s ease;
  animation: rise .6s ease backwards;}}
div[data-testid="stPlotlyChart"]:hover {{transform: translateY(-6px);
  box-shadow: 0 20px 40px rgba(23,33,43,.18); border-color: {TEAL};}}
div[data-testid="stDataFrame"] {{border-radius:14px; transition: box-shadow .25s ease;}}
div[data-testid="stDataFrame"]:hover {{box-shadow: 0 12px 28px rgba(23,33,43,.14);}}
button[data-baseweb="tab"] {{transition: transform .2s ease, color .2s ease;}}
button[data-baseweb="tab"]:hover {{transform: translateY(-2px); color: {TEAL};}}
.stButton > button {{transition: transform .2s ease, box-shadow .2s ease;}}
.stButton > button:hover {{transform: translateY(-3px); box-shadow: 0 10px 20px rgba(11,110,79,.22);}}
@keyframes rise {{from {{opacity:0; transform: translateY(16px);}} to {{opacity:1; transform:none;}}}}
@media (prefers-reduced-motion: reduce) {{
  .kpi, .icard, .ccard, div[data-testid="stPlotlyChart"] {{animation:none; transition:none;}}
  .kpi:hover, .icard:hover, .ccard:hover, div[data-testid="stPlotlyChart"]:hover {{transform:none;}}
}}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ data
@st.cache_data
def load(path):
    return pd.read_csv(path)


def pick(cols, *keys):
    for k in keys:
        for c in cols:
            if k in c.lower():
                return c
    return None


raw = load(CSV_PATH)
NAME = pick(raw.columns, "influencer_name", "username", "handle", "name")
FOLL = pick(raw.columns, "follower")
ENG = pick(raw.columns, "authentic_engagement", "engagement")
NICHE = pick(raw.columns, "niche", "category", "industry")
CTRY = pick(raw.columns, "country", "location")

if not (NAME and FOLL and ENG):
    st.error("Could not find the name / followers / engagement column. Available columns:")
    st.write(list(raw.columns))
    st.stop()


@st.cache_data
def prep(d):
    d = d.copy()
    d[FOLL] = pd.to_numeric(d[FOLL], errors="coerce")
    d[ENG] = pd.to_numeric(d[ENG], errors="coerce")
    d = d.dropna(subset=[FOLL, ENG])
    d = d[d[FOLL] > 0].drop_duplicates(subset=[NAME]).reset_index(drop=True)
    d[NAME] = d[NAME].astype(str)
    d["niche_"] = d[NICHE].fillna("Unknown").astype(str) if NICHE else "Unknown"
    d["country_"] = d[CTRY].fillna("Unknown").astype(str) if CTRY else "Unknown"
    d["er"] = d[ENG] / d[FOLL] * 100 if d[ENG].max() > 100 else d[ENG]
    d["tier"] = pd.cut(d[FOLL], [0, 1e4, 1e5, 5e5, 1e6, np.inf],
                       labels=TIERS, right=False).astype(str)
    d["r_foll"] = d[FOLL].rank(pct=True)
    d["r_eng"] = d[ENG].rank(pct=True)
    d["r_er"] = d["er"].rank(pct=True)
    d["er_pct"] = d.groupby("tier")["er"].rank(pct=True)
    d["collab_score"] = (100 * (0.5 * d["r_er"] + 0.3 * d["r_eng"]
                                + 0.2 * d["r_foll"])).round(1)
    d["flag"] = np.where(d["er_pct"] < 0.10, "⚠️ Low ER", "✅ OK")
    d["bubble"] = np.sqrt(d[ENG].clip(lower=1))
    return d


df = prep(raw)


def human(n):
    for u, v in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= v:
            return f"{n / v:.1f}{u}"
    return f"{n:.0f}"


def kpi(label, value, sub="", c=""):
    return (f'<div class="kpi {c}"><div class="l">{label}</div>'
            f'<div class="v">{value}</div><div class="s">{sub}</div></div>')


def sec(title, sub=""):
    st.markdown(f'<div class="sec">{title}</div><div class="secsub">{sub}</div>',
                unsafe_allow_html=True)


def style(fig, h=380):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", height=h,
                      margin=dict(l=10, r=10, t=56, b=10),
                      title_font=dict(size=16, color=INK),
                      font=dict(family="Inter, sans-serif", color=INK),
                      colorway=[TEAL, CORAL, AMBER, BLUE, "#7A8B99"])
    fig.update_xaxes(gridcolor="#E7E0D2")
    fig.update_yaxes(gridcolor="#E7E0D2")
    return fig


def ring_color(score):
    return TEAL if score >= 66 else AMBER if score >= 40 else CORAL


def creator_card(rank, r, score, why=""):
    p = max(0, min(100, float(score)))
    c = ring_color(p)
    return (
        f'<div class="ccard"><div class="rk">{rank}</div>'
        f'<div class="ring" style="background:conic-gradient({c} {p * 3.6}deg,{SAND} 0)">'
        f'<span>{p:.0f}</span></div><div>'
        f'<div class="cn">{html.escape(str(r[NAME]))}</div>'
        f'<div class="cs">{html.escape(r["niche_"])} · {html.escape(r["country_"])} · '
        f'{r["tier"].split()[0]}</div>'
        f'<div class="cstat"><b>{human(r[FOLL])}</b> followers · '
        f'<b>{r["er"]:.2f}%</b> ER</div>'
        f'<div class="cw">{html.escape(why)}</div></div></div>')


COLS = {
    NAME: st.column_config.TextColumn("Influencer"),
    "niche_": st.column_config.TextColumn("Niche"),
    "country_": st.column_config.TextColumn("Country"),
    "tier": st.column_config.TextColumn("Tier"),
    FOLL: st.column_config.NumberColumn("Followers", format="%d"),
    ENG: st.column_config.NumberColumn("Engagement", format="%d"),
    "er": st.column_config.NumberColumn("ER %", format="%.2f"),
    "collab_score": st.column_config.ProgressColumn(
        "Collab score", min_value=0, max_value=100, format="%.0f"),
    "flag": st.column_config.TextColumn("Audience check"),
}
SHOW = [NAME, "niche_", "country_", "tier", FOLL, ENG, "er", "collab_score", "flag"]


def table(d, key=None):
    st.dataframe(d[SHOW], column_config=COLS, hide_index=True, width="stretch", key=key)


# ------------------------------------------------------------------ filters (pop-up)
niches = sorted(df["niche_"].unique())
countries = sorted(df["country_"].unique())
er_cap = max(1.0, float(min(df["er"].max(), 20)))
FR_OPTS = [0, 1e4, 1e5, 5e5, 1e6, 5e6, 1e7, 5e7, 1e9]
FR_FULL = (FR_OPTS[0], FR_OPTS[-1])


def fr_label(x):
    return "Any" if x >= 1e9 else human(x)


def reset_filters():
    for k in ("f_n", "f_c", "f_t"):
        st.session_state[k] = []
    st.session_state["f_er"] = 0.0
    st.session_state["f_fr"] = FR_FULL
    st.session_state["f_safe"] = False


st.markdown('<div class="eyebrow">INFLUENCER INTELLIGENCE</div>'
            '<div class="hero">Find the creators who <em>actually</em> move people.</div>'
            '<div class="sub">CollabConnect Analytics: discover, benchmark and match '
            'creators to brands, with AI.</div>', unsafe_allow_html=True)

fbar = st.columns([1.2, 7])
with fbar[0].popover("🎚️ Filters"):
    st.markdown("**Filter every dashboard, KPI and chart**")
    p1, p2 = st.columns(2)
    sel_n = p1.multiselect("Niche", niches, key="f_n")
    sel_c = p2.multiselect("Country", countries, key="f_c")
    sel_t = p1.multiselect("Follower tier", TIERS, key="f_t")
    min_er = p2.slider("Min engagement rate (%)", 0.0, er_cap, 0.0, 0.1, key="f_er")
    fr_lo, fr_hi = st.select_slider("Followers range", options=FR_OPTS, value=FR_FULL,
                                    format_func=fr_label, key="f_fr")
    safe = st.checkbox("Hide low-engagement-risk profiles", key="f_safe")
    st.button("↺ Reset filters", on_click=reset_filters)

f = df.copy()
chips_f = []
if sel_n:
    f = f[f["niche_"].isin(sel_n)]
    chips_f.append("Niche: " + ", ".join(sel_n[:3]) + ("…" if len(sel_n) > 3 else ""))
if sel_c:
    f = f[f["country_"].isin(sel_c)]
    chips_f.append("Country: " + ", ".join(sel_c[:3]) + ("…" if len(sel_c) > 3 else ""))
if sel_t:
    f = f[f["tier"].isin(sel_t)]
    chips_f.append("Tier: " + ", ".join(t.split()[0] for t in sel_t))
if min_er > 0:
    f = f[f["er"] >= min_er]
    chips_f.append(f"ER ≥ {min_er:.1f}%")
if (fr_lo, fr_hi) != FR_FULL:
    f = f[(f[FOLL] >= fr_lo) & (f[FOLL] <= (fr_hi if fr_hi < 1e9 else 1e12))]
    chips_f.append(f"Followers {fr_label(fr_lo)} to {fr_label(fr_hi)}")
if safe:
    f = f[f["flag"] == "✅ OK"]
    chips_f.append("Low-ER hidden")

fbar[1].markdown(
    "".join(f'<span class="chip">{html.escape(c)}</span>' for c in chips_f)
    if chips_f else f'<span class="secsub">Showing all {len(df):,} creators. '
                    f'Use Filters to narrow every dashboard.</span>',
    unsafe_allow_html=True)

if f.empty:
    st.warning("No influencers match the current filters. Open Filters and press Reset.")
    st.stop()

tabs = st.tabs([
    "Pulse",
    "AI Studio",
    "Head-to-head",
    "Ask AI",
    "Admin Overview",
    "Influencer Analytics",
    "Campaign Analytics",
    "Financial Analytics",
])


# ================================================================== 1 PULSE
def insights(d):
    out = []
    g = d.groupby("niche_").agg(n=(NAME, "count"), er=("er", "median"))
    g = g[g["n"] >= 5]
    if len(g):
        b = g["er"].idxmax()
        out.append(("BEST NICHE", f"<b>{html.escape(b)}</b> leads on median engagement rate "
                                  f"({g.loc[b, 'er']:.2f}%)."))
    t = d.groupby("tier")["er"].median()
    out.append(("BEST TIER", f"<b>{t.idxmax().split()[0]}</b> creators have the highest "
                             f"median ER ({t.max():.2f}%)."))
    low = (d["flag"] != "✅ OK").mean() * 100
    out.append(("WATCH OUT", f"<b>{low:.0f}%</b> of profiles show unusually low engagement "
                             f"for their tier. Verify before a collab."))
    top = d.nlargest(1, "collab_score").iloc[0]
    out.append(("TOP PICK", f"<b>{html.escape(top[NAME])}</b> has the highest collab "
                            f"score ({top['collab_score']:.0f}/100)."))
    return out


with tabs[0]:
    k = st.columns(5)
    k[0].markdown(kpi("Creators", f"{len(f):,}", f"of {len(df):,} in dataset"), unsafe_allow_html=True)
    k[1].markdown(kpi("Total reach", human(f[FOLL].sum()), "combined followers", "c2"), unsafe_allow_html=True)
    k[2].markdown(kpi("Avg followers", human(f[FOLL].mean()), "", "c3"), unsafe_allow_html=True)
    k[3].markdown(kpi("Median ER", f"{f['er'].median():.2f}%", "engagement / followers", "c4"), unsafe_allow_html=True)
    k[4].markdown(kpi("Niches", f"{f['niche_'].nunique()}", f"{f['country_'].nunique()} countries"), unsafe_allow_html=True)

    sec("Market read", "Auto-generated from the creators currently in view")
    ic = st.columns(4)
    for col, (t, msg) in zip(ic, insights(f)):
        col.markdown(f'<div class="icard"><div class="t">{t}</div>{msg}</div>',
                     unsafe_allow_html=True)

    sec("Top creators right now", "Ranked by collab score: engagement rate, engagement volume and reach")
    top6 = f.nlargest(6, "collab_score")
    cc = st.columns(3)
    for i, (_, r) in enumerate(top6.iterrows()):
        cc[i % 3].markdown(creator_card(i + 1, r, r["collab_score"],
                                        "Audience check: " + r["flag"].split()[-1] + ("" if r["flag"].endswith("OK") else " ER")),
                           unsafe_allow_html=True)

    sec("The numbers behind it")
    c1, c2 = st.columns(2)
    t10 = f.nlargest(10, FOLL).assign(lbl=lambda x: x["er"].round(2).astype(str) + "% ER")
    c1.plotly_chart(style(px.bar(
        t10, x=FOLL, y=NAME, orientation="h", text="lbl",
        title="Top 10 by followers").update_traces(marker_color=TEAL, textposition="inside",
                                                   textfont_color="white")
        .update_yaxes(autorange="reversed", title="")), width="stretch")
    tr = f.groupby("tier")["er"].median().reindex(TIERS).dropna().reset_index()
    c2.plotly_chart(style(px.bar(
        tr, x="tier", y="er", color="tier", color_discrete_map=TIER_COLORS,
        title="Median engagement rate by tier").update_layout(showlegend=False)),
        width="stretch")
    cn = f["country_"].value_counts().head(10).reset_index()
    cn.columns = ["country", "creators"]
    st.plotly_chart(style(px.bar(
        cn, x="country", y="creators", title="Where the creators are (top 10 countries)"
    ).update_traces(marker_color=BLUE), h=320), width="stretch")


# ===================================================== natural-language search helpers
# (used by the Ask AI chatbot's basic mode; the Discover tab itself was removed)
STOP = {"with", "and", "from", "that", "over", "under", "above", "below", "more",
        "than", "less", "influencers", "influencer", "creators", "top", "best",
        "high", "low", "engagement", "followers", "show", "find", "give", "the",
        "for", "least", "most"}


def nl_search(q, d):
    ql = q.lower()
    words = set(re.findall(r"[a-z]+", ql))
    chips, r = [], d

    def val(m):
        v = float(m.group(1))
        u = m.group(2)
        return v * (1e6 if u == "m" else 1e3 if u == "k" else 1)

    mn = re.search(r"(?:above|over|more than|greater than|>|at least)\s*"
                   r"(\d+(?:\.\d+)?)\s*([km])?\b", ql)
    mxm = re.search(r"(?:below|under|less than|<|at most)\s*"
                    r"(\d+(?:\.\d+)?)\s*([km])?\b", ql)
    if mn:
        r = r[r[FOLL] >= val(mn)]
        chips.append(f"followers ≥ {human(val(mn))}")
    if mxm:
        r = r[r[FOLL] <= val(mxm)]
        chips.append(f"followers ≤ {human(val(mxm))}")
    tsel = [t for t in TIERS if t.split()[0].lower() in words]
    if tsel:
        r = r[r["tier"].isin(tsel)]
        chips.append("tier: " + ", ".join(t.split()[0] for t in tsel))
    nm = []
    for v in d["niche_"].unique():
        toks = [t for t in re.findall(r"[a-z]+", v.lower())
                if len(t) >= 4 and t not in STOP]
        if v != "Unknown" and any(t in words for t in toks):
            nm.append(v)
    if nm:
        r = r[r["niche_"].isin(nm)]
        chips.append("niche: " + ", ".join(nm[:3]))
    cm = [v for v in d["country_"].unique() if len(v) >= 3 and v != "Unknown"
          and re.search(r"\b" + re.escape(v.lower()) + r"\b", ql)]
    if cm:
        r = r[r["country_"].isin(cm)]
        chips.append("country: " + ", ".join(cm))
    if "high engagement" in ql and len(r):
        r = r[r["er"] >= r["er"].quantile(0.75)]
        chips.append("top 25% engagement rate")
    n = re.search(r"top\s*(\d+)", ql)
    r = r.sort_values("collab_score", ascending=False)
    if n:
        r = r.head(int(n.group(1)))
        chips.append(f"top {n.group(1)}")
    return r, chips


# ================================================================ 2 AI STUDIO
CLAUDE_MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
GEM_URL = "https://generativelanguage.googleapis.com/v1beta"


def get_key():
    return (ai.get_key() or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY") or "").strip()


def provider(key=None):
    key = key or get_key()
    if key.startswith("sk-ant-"):
        return "claude"
    if key.startswith("AIza"):
        return "gemini"
    return None


@st.cache_data(ttl=3600, show_spinner=False)
def gemini_models(key):
    ms = []
    try:
        r = requests.get(f"{GEM_URL}/models", headers={"x-goog-api-key": key},
                         params={"pageSize": 200}, timeout=20)
        for m in r.json().get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []):
                ms.append(m["name"].split("/")[-1])
    except Exception:
        pass
    bad = ("image", "tts", "live", "audio", "embedding", "robotics", "computer", "native",
           "imagen", "veo", "transcribe", "gemma", "learnlm", "aqa", "thinking-exp")
    flash = sorted({m for m in ms if "flash" in m and not any(x in m for x in bad)},
                   reverse=True)
    stable = [m for m in flash if "preview" not in m and "exp" not in m]
    rest = [m for m in flash if m not in stable]
    return stable + rest + ["gemini-flash-latest", "gemini-flash-lite-latest"]


def model_name():
    p = provider()
    if p == "claude":
        return st.session_state.get("api_model_claude") or CLAUDE_MODELS[0]
    if p == "gemini":
        return st.session_state.get("api_model_gemini") or gemini_models(get_key())[0]
    return ""


def llm(prompt):
    key = get_key()
    p = provider(key)
    try:
        if p == "claude":
            r = requests.post(API_URL, timeout=60, headers={
                "x-api-key": key, "anthropic-version": "2023-06-01",
                "content-type": "application/json"},
                json={"model": model_name(), "max_tokens": 900,
                      "messages": [{"role": "user", "content": prompt}]})
            if r.status_code != 200:
                return None
            return "".join(b.get("text", "") for b in r.json()["content"])
        if p == "gemini":
            r = requests.post(f"{GEM_URL}/models/{model_name()}:generateContent", timeout=60,
                              headers={"x-goog-api-key": key, "content-type": "application/json"},
                              json={"contents": [{"role": "user", "parts": [{"text": prompt}]}]})
            if r.status_code != 200:
                return None
            parts = r.json()["candidates"][0]["content"]["parts"]
            return "".join(x.get("text", "") for x in parts if not x.get("thought")) or None
    except Exception:
        return None
    return None


def template_brief(brand, product, niche, goal, budget, picks):
    reels = max(1, int(budget // 8000))
    return f"""
**Campaign brief: {brand}**

**Product:** {product}  
**Goal:** {goal}  
**Niche focus:** {niche}  
**Budget:** INR {budget:,} (about {reels} reel(s) + stories)  
**Shortlist:** {", ".join(picks[NAME].head(3))}

**Content ideas:** unboxing reel, "a day with {product}" story series, honest review with a follower discount code.  
**Deliverables:** {reels} reel(s), 3 story frames, 1 post  
**Timeline:** Week 1 brief and shipping, Week 2 content, Week 3 posting, Week 4 report
"""


def template_captions(brand, product):
    tag = brand.replace(" ", "")
    return [f"Obsessed with {product} from {brand}! Who else needs this? #{tag} #MustHave",
            f"Proud to partner with {brand}. {product} delivers quality you can trust. #Partnership",
            f"Small moments, big smiles. Thank you {brand} for {product}. #{tag} #Collab"]


def lookalikes(name, d, k=6):
    X = np.column_stack([np.log10(d[FOLL]), np.log10(d[ENG].clip(lower=1)),
                         d["er"].clip(upper=d["er"].quantile(0.99))])
    X = (X - X.mean(0)) / (X.std(0) + 1e-9)
    i = d.index[d[NAME] == name][0]
    sims = (X @ X[i]) / (np.linalg.norm(X, axis=1) * np.linalg.norm(X[i]) + 1e-9)
    sims = sims + 0.15 * (d["niche_"] == d.loc[i, "niche_"]).to_numpy()
    out = d.copy()
    out["similarity"] = np.clip(sims, 0, 1.0) * 100
    return out.drop(index=i).sort_values("similarity", ascending=False).head(k)


def verdict(r):
    bits = []
    if r["er_pct"] >= 0.8:
        bits.append(f"engagement rate beats {r['er_pct'] * 100:.0f}% of its tier")
    elif r["er_pct"] < 0.1:
        bits.append("engagement rate is unusually low for its tier, so verify audience quality")
    else:
        bits.append("engagement is typical for its tier")
    if r["r_foll"] >= 0.9:
        bits.append("very high reach")
    elif r["r_foll"] <= 0.3:
        bits.append("smaller reach, likely a more niche audience")
    s = "; ".join(bits)
    return s[0].upper() + s[1:] + "."


def pbar(label, p):
    p = max(0, min(100, p))
    return (f'<div class="plabel"><span>{label}</span><span>{p:.0f}th percentile</span></div>'
            f'<div class="pbar"><div style="width:{p}%"></div></div>')


with tabs[1]:
    live = bool(get_key() and provider())
    sec("AI Studio", "Live generative text: " + ("ON" if live else
        "off (smart template mode). Matching, scoring and lookalikes run locally on your data."))
    s1, s2, s3, s4, s5 = st.tabs(["Brand match + campaign", "Lookalike finder",
                                  "Creator X-ray", "Caption generator", "Campaign report"])

    with s1:
        st.caption("The dashboard filters (top of the page) apply to this shortlist.")
        a, b = st.columns(2)
        brand = a.text_input("Brand", "Brew Cafe")
        product = a.text_input("Product", "Cold coffee range")
        b_niche = b.selectbox("Influencer niche", ["Any"] + niches)
        goal = b.selectbox("Campaign goal", ["Awareness (reach)", "Engagement",
                                             "Sales (balanced)"])
        a2, b2 = st.columns(2)
        b_tiers = a2.multiselect("Follower tiers (empty = all)", TIERS, key="bt")
        budget = b2.number_input("Budget (INR)", 5000, 10000000, 50000, step=5000)
        n_pick = a2.slider("How many creators", 3, 10, 6)
        excl = b2.checkbox("Exclude low-engagement-risk profiles", True)

        if st.button("Find best creators and build campaign", type="primary"):
            pool = f.copy()
            if b_niche != "Any":
                pool = pool[pool["niche_"] == b_niche]
            if b_tiers:
                pool = pool[pool["tier"].isin(b_tiers)]
            if excl:
                pool = pool[pool["flag"] == "✅ OK"]
            if pool.empty:
                st.warning("No creator matches these criteria. Try relaxing them.")
            else:
                w = {"Awareness (reach)": (0.6, 0.15, 0.25), "Engagement": (0.1, 0.6, 0.3),
                     "Sales (balanced)": (0.3, 0.4, 0.3)}[goal]
                pool = pool.copy()
                pool["match"] = 100 * (w[0] * pool["r_foll"] + w[1] * pool["r_er"]
                                       + w[2] * pool["r_eng"])
                picks = pool.sort_values("match", ascending=False).head(n_pick)
                st.session_state["last_picks"] = picks
                st.session_state["last_brief"] = {"brand": brand, "product": product,
                                                  "goal": goal, "budget": budget}
                sec("Your shortlist", f"Ranked for goal: {goal}")
                cols = st.columns(2)
                for i, (_, r) in enumerate(picks.iterrows()):
                    why = f"ER {r['er']:.2f}%, better than {r['er_pct'] * 100:.0f}% of its tier"
                    cols[i % 2].markdown(creator_card(i + 1, r, r["match"], why),
                                         unsafe_allow_html=True)
                niche_txt = b_niche if b_niche != "Any" else "mixed"
                text = llm(f"Write a concise influencer campaign brief (under 220 words) "
                           f"and 3 Instagram captions with hashtags.\nBrand: {brand}\n"
                           f"Product: {product}\nGoal: {goal}\nNiche: {niche_txt}\n"
                           f"Budget: INR {budget}\nShortlist: {', '.join(picks[NAME])}")
                sec("Campaign brief")
                if text:
                    st.markdown(text)
                else:
                    st.markdown(template_brief(brand, product, niche_txt, goal, budget, picks))
                    st.markdown("**Caption ideas**")
                    for i, c in enumerate(template_captions(brand, product), 1):
                        st.write(f"{i}. {c}")

    with s2:
        ordered = df.sort_values(FOLL, ascending=False)[NAME].tolist()
        who = st.selectbox("Pick a creator", ordered, key="look_who")
        if st.button("Find similar creators"):
            sim = lookalikes(who, df)
            cols = st.columns(2)
            for i, (_, r) in enumerate(sim.iterrows()):
                cols[i % 2].markdown(creator_card(i + 1, r, r["similarity"],
                                                  "similarity to " + who),
                                     unsafe_allow_html=True)

    with s3:
        who2 = st.selectbox("Pick a creator", df.sort_values(FOLL, ascending=False)[NAME].tolist(),
                            key="xray_who")
        r = df[df[NAME] == who2].iloc[0]
        left, right = st.columns([1, 1.3])
        left.markdown(creator_card("", r, r["collab_score"], "Collab score"),
                      unsafe_allow_html=True)
        left.markdown(f'<div class="icard"><div class="t">VERDICT</div>{html.escape(verdict(r))}'
                      f'<br><br>Audience check: <b>{r["flag"]}</b></div>', unsafe_allow_html=True)
        right.markdown(pbar("Reach", r["r_foll"] * 100)
                       + pbar("Engagement volume", r["r_eng"] * 100)
                       + pbar("Engagement rate (overall)", r["r_er"] * 100)
                       + pbar("Engagement rate (within tier)", r["er_pct"] * 100),
                       unsafe_allow_html=True)

    with s4:
        sec("Caption generator", "Claude writes captions in your tone and language")
        k1, k2 = st.columns(2)
        cap_brand = k1.text_input("Brand", "Brew Cafe", key="cap_brand")
        cap_product = k2.text_input("Product", "Cold coffee range", key="cap_product")
        cap_platform = k1.selectbox("Platform", ["Instagram", "YouTube Shorts", "LinkedIn"],
                                    key="cap_platform")
        cap_tone = k2.selectbox("Tone", ["Fun", "Professional", "Emotional", "Trendy"],
                                key="cap_tone")
        cap_lang = k1.selectbox("Language", ["English", "Hindi", "Marathi", "Hinglish"],
                                key="cap_lang")
        cap_n = k2.slider("Number of captions", 1, 10, 3, key="cap_n")
        cap_tags = st.checkbox("Add hashtags", True, key="cap_tags")
        if st.button("Generate captions", type="primary", key="cap_go"):
            with st.spinner("Writing captions..."):
                caps, ok = ai.generate_captions({
                    "brand": cap_brand, "product": cap_product, "platform": cap_platform,
                    "tone": cap_tone, "language": cap_lang, "count": cap_n,
                    "hashtags": cap_tags})
            st.markdown(caps)
            st.caption("Live Claude" if ok else
                       "Template mode: paste a Claude key (sk-ant-...) in Ask AI > AI settings")

    with s5:
        sec("Campaign report", "Built from the shortlist you generated in 'Brand match + campaign'")
        picks_saved = st.session_state.get("last_picks")
        if picks_saved is None:
            st.info("First generate a shortlist in the 'Brand match + campaign' tab.")
        else:
            if st.button("Generate report", type="primary", key="rep_go"):
                rep_df = picks_saved[[NAME, "niche_", "country_", "tier", FOLL, "er",
                                      "collab_score", "flag"]].rename(columns={
                    NAME: "Influencer", "niche_": "Niche", "country_": "Country",
                    "tier": "Tier", FOLL: "followers", "er": "engagement_rate",
                    "collab_score": "Collab score", "flag": "Audience check"})
                with st.spinner("Building report..."):
                    report, ok = ai.generate_report(st.session_state["last_brief"], rep_df)
                st.session_state["last_report"] = (report, ok)
            if "last_report" in st.session_state:
                report, ok = st.session_state["last_report"]
                st.markdown(report)
                st.caption("Summary by Claude" if ok else "Template summary (no valid Claude key)")
                st.download_button("Download report (.md)", report,
                                   file_name="campaign_report.md", key="rep_dl")


# ============================================================= 3 HEAD-TO-HEAD
with tabs[2]:
    sec("Head-to-head", "Pick 2 to 4 creators and compare them side by side")
    default = f.nlargest(3, "collab_score")[NAME].tolist()
    chosen = st.multiselect("Creators", df[NAME].tolist(), default=default,
                            max_selections=4, label_visibility="collapsed")
    if len(chosen) >= 2:
        sub = df[df[NAME].isin(chosen)]
        cats = ["Reach", "Engagement volume", "Engagement rate", "Collab score"]
        fig = go.Figure()
        for (_, r), col in zip(sub.iterrows(), [TEAL, CORAL, AMBER, BLUE]):
            vals = [r["r_foll"] * 100, r["r_eng"] * 100, r["r_er"] * 100, r["collab_score"]]
            fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=cats + cats[:1],
                                          fill="toself", name=r[NAME], opacity=0.55,
                                          line=dict(color=col)))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], gridcolor="#E7E0D2")))
        st.plotly_chart(style(fig, 460), width="stretch")
        table(sub, key="compare_table")
    else:
        st.info("Select at least 2 creators to compare.")


# ================================================================
# ANALYTICS DASHBOARDS: Admin, Influencer, Campaign, Financial
# Creator numbers come from influencers_clean.csv.
# Campaign and financial numbers appear ONLY when real database exports exist in
# analytics/data/processed/ : brands.csv, campaigns.csv, transactions.csv
# No dummy data is ever shown.
DATA_DIR = Path(__file__).parent / "data" / "processed"


def load_optional(name):
    p = DATA_DIR / name
    if not p.exists():
        return None
    try:
        d = pd.read_csv(p)
    except Exception:
        return None
    return d if len(d) else None


def num(d, col):
    return pd.to_numeric(d[col], errors="coerce")


def month_series(d, col):
    return pd.to_datetime(d[col], errors="coerce").dt.to_period("M").astype(str)


def need_data(fname, hint):
    st.info("No real data is connected yet, so nothing is shown here (no dummy numbers). "
            f"Export the table from the project database to analytics/data/processed/{fname}. "
            + hint)


def kpi_row(items):
    """items = [(label, value, sub), ...] -> a row of Pulse-style KPI cards."""
    shades = ["", "c2", "c3", "c4"]
    for col, (i, (label, value, sub)) in zip(st.columns(len(items)), enumerate(items)):
        col.markdown(kpi(label, value, sub, shades[i % 4]), unsafe_allow_html=True)
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)


def conn_kpi(label, d, what):
    """Real count when the export exists, otherwise an honest 'not connected'."""
    if d is None:
        return (label, "-", "Not connected yet")
    return (label, f"{len(d):,}", what)


def awaiting_panel(fname, kpi_labels, planned_charts, expected_cols):
    """Dashboard skeleton shown while real data is missing. Shows NO numbers."""
    st.markdown(
        '<span class="chip" style="background:#FFF3D6; border-color:#F2D58A; color:#8A6100;">'
        f'● Waiting for data export: {html.escape(fname)}</span>',
        unsafe_allow_html=True)
    kpi_row([(label, "-", "Awaiting data") for label in kpi_labels])

    sec("Charts that appear here automatically",
        "Each chart is drawn from real marketplace records as soon as the export exists. "
        "Nothing is estimated or made up.")
    pc = st.columns(2)
    for i, (title, desc) in enumerate(planned_charts):
        pc[i % 2].markdown(
            f'<div class="icard"><div class="t">PLANNED CHART</div>'
            f'<b>{html.escape(title)}</b><br>{html.escape(desc)}</div>'
            f"<div style='height:12px'></div>", unsafe_allow_html=True)

    sec("Data this dashboard expects", "Column names do not need to match exactly; "
        "the dashboard looks for these words.")
    st.dataframe(pd.DataFrame(expected_cols, columns=["Column", "Used for"]),
                 hide_index=True, width="stretch")

    sec("How the data arrives")
    st.markdown(
        f"1. Campaigns, applications and payments are created in the CollabConnect "
        f"marketplace app.\n"
        f"2. Run the export script to write `analytics/data/processed/{fname}`:\n")
    st.code("python analytics/export_data.py", language="bash")
    st.markdown("3. Refresh this page. The charts above fill in by themselves.")


brands_df = load_optional("brands.csv")
camp_df = load_optional("campaigns.csv")
tx_df = load_optional("transactions.csv")
collab_df = load_optional("collaborations.csv")


# ------------------------------------------------------------ ADMIN OVERVIEW
with tabs[4]:
    sec("Admin Overview", "Platform KPIs. Brand, campaign and payment numbers show only "
        "when real database exports are connected.")
    kpi_row([
        ("Total creators", f"{len(f):,}", f"of {len(df):,} in dataset"),
        ("Total reach", human(f[FOLL].sum()), "combined followers"),
        ("Niches", f"{f['niche_'].nunique()}", "in current view"),
        ("Countries", f"{f['country_'].nunique()}", "in current view"),
    ])
    kpi_row([
        conn_kpi("Brands", brands_df, "from database export"),
        conn_kpi("Campaigns", camp_df, "from database export"),
        conn_kpi("Transactions", tx_df, "from database export"),
        ("Low-ER profiles", f"{(f['flag'] != '✅ OK').mean() * 100:.0f}%",
         "verify before a collab"),
    ])

    ad1, ad2 = st.columns(2)
    tier_cnt = (f.groupby("tier").size().reindex(TIERS).dropna().astype(int)
                .reset_index(name="creators"))
    ad1.plotly_chart(style(px.bar(
        tier_cnt, x="tier", y="creators", color="tier", color_discrete_map=TIER_COLORS,
        title="Creators by follower tier").update_layout(showlegend=False)),
        width="stretch")
    cty = f["country_"].value_counts().head(10).reset_index()
    cty.columns = ["country", "creators"]
    ad2.plotly_chart(style(px.bar(
        cty, x="country", y="creators", title="Top 10 countries by creators"
    ).update_traces(marker_color=BLUE)), width="stretch")

    risk = f["flag"].value_counts().reset_index()
    risk.columns = ["Audience status", "Creators"]
    st.plotly_chart(style(px.pie(
        risk, names="Audience status", values="Creators", hole=0.45,
        title="Audience engagement risk"), 360), width="stretch")

    sec("Data sources", "What this dashboard is currently connected to")
    src_rows = [
        {"Source": "Creators (influencers_clean.csv)", "Status": "Connected",
         "Rows": f"{len(df):,}"},
        {"Source": "Brands (brands.csv)",
         "Status": "Connected" if brands_df is not None else "Not connected",
         "Rows": f"{len(brands_df):,}" if brands_df is not None else "-"},
        {"Source": "Campaigns (campaigns.csv)",
         "Status": "Connected" if camp_df is not None else "Not connected",
         "Rows": f"{len(camp_df):,}" if camp_df is not None else "-"},
        {"Source": "Applications (collaborations.csv)",
         "Status": "Connected" if collab_df is not None else "Not connected",
         "Rows": f"{len(collab_df):,}" if collab_df is not None else "-"},
        {"Source": "Transactions (transactions.csv)",
         "Status": "Connected" if tx_df is not None else "Not connected",
         "Rows": f"{len(tx_df):,}" if tx_df is not None else "-"},
    ]
    st.dataframe(pd.DataFrame(src_rows), hide_index=True, width="stretch")


# ------------------------------------------------------- INFLUENCER ANALYTICS
with tabs[5]:
    sec("Influencer Analytics", "Creator market analysis from the dataset "
        "(follows the dashboard filters)")
    kpi_row([
        ("Creators", f"{len(f):,}", f"of {len(df):,} in dataset"),
        ("Combined followers", human(f[FOLL].sum()), "total reach"),
        ("Avg engagement rate", f"{f['er'].mean():.2f}%", "mean of all creators"),
        ("Median engagement rate", f"{f['er'].median():.2f}%", "engagement / followers"),
    ])

    sec("Top influencers", "Ranked by collab score")
    table(f.nlargest(15, "collab_score"), key="inf_top_table")

    sec("Niche analysis")
    nd = (f.groupby("niche_").agg(creators=(NAME, "count"), avg_er=("er", "mean"),
                                  followers=(FOLL, "sum")).reset_index())
    n1, n2 = st.columns(2)
    n1.plotly_chart(style(px.bar(
        nd.nlargest(10, "creators"), x="niche_", y="creators",
        title="Top 10 niches by creator count"
    ).update_traces(marker_color=TEAL).update_xaxes(title="")), width="stretch")
    nd3 = nd[nd["creators"] >= 3]
    if len(nd3):
        n2.plotly_chart(style(px.bar(
            nd3.nlargest(10, "avg_er"), x="niche_", y="avg_er",
            title="Top 10 niches by average engagement rate (3+ creators)"
        ).update_traces(marker_color=CORAL).update_xaxes(title="")
         .update_yaxes(title="Avg ER %")), width="stretch")

    sec("Country distribution")
    cd2 = (f.groupby("country_").agg(creators=(NAME, "count"), avg_er=("er", "mean"))
           .reset_index().sort_values("creators", ascending=False).head(10))
    g1, g2 = st.columns(2)
    g1.plotly_chart(style(px.pie(
        cd2, names="country_", values="creators", hole=0.45,
        title="Creators by country (top 10)")), width="stretch")
    g2.plotly_chart(style(px.bar(
        cd2, x="country_", y="avg_er", title="Average engagement rate by country"
    ).update_traces(marker_color=BLUE).update_xaxes(title="")
     .update_yaxes(title="Avg ER %")), width="stretch")

    sec("Influencer tiers")
    td2 = (f.groupby("tier").agg(creators=(NAME, "count"), median_er=("er", "median"))
           .reindex(TIERS).dropna().reset_index())
    t1, t2 = st.columns(2)
    t1.plotly_chart(style(px.bar(
        td2, x="tier", y="creators", color="tier", color_discrete_map=TIER_COLORS,
        title="Creators by tier").update_layout(showlegend=False)), width="stretch")
    t2.plotly_chart(style(px.bar(
        td2, x="tier", y="median_er", color="tier", color_discrete_map=TIER_COLORS,
        title="Median engagement rate by tier").update_layout(showlegend=False)),
        width="stretch")

    sec("Followers vs engagement rate")
    sc = f.sample(min(len(f), 1500), random_state=1)
    st.plotly_chart(style(px.scatter(
        sc, x=FOLL, y="er", color="tier", log_x=True, hover_name=NAME, opacity=0.8,
        color_discrete_map=TIER_COLORS,
        labels={FOLL: "Followers", "er": "Engagement rate %"}), 460), width="stretch")

    st.download_button("Download influencer analytics (CSV)",
                       f[SHOW].to_csv(index=False).encode("utf-8"),
                       file_name="influencer_analytics.csv", mime="text/csv", key="inf_dl")


# --------------------------------------------------------- CAMPAIGN ANALYTICS
with tabs[6]:
    sec("Campaign Analytics", "Built only from real campaign records in the project database")
    if camp_df is None:
        awaiting_panel(
            "campaigns.csv",
            ["Total campaigns", "Total budget", "Average budget"],
            [("Campaigns by category", "How many campaigns each niche or category runs."),
             ("Campaigns by status", "Share of active, completed and cancelled campaigns."),
             ("Campaigns per month", "Monthly campaign trend from the created date."),
             ("Total budget by category", "Where brands put the most budget."),
             ("Top brands by campaign budget", "Which brands commit the largest budgets.")],
            [("niche (or category)", "Campaigns by category, budget by category"),
             ("budget_max (or budget)", "Total and average budget, budget charts"),
             ("status", "Campaign status split"),
             ("created_at / start_date", "Monthly campaign trend"),
             ("brand_name", "Top brands by budget"),
             ("collaborations.csv: status", "Applications by status")])
    else:
        cmp_d = camp_df.copy()
        c_cat = pick(cmp_d.columns, "category", "niche", "industry")
        c_bud = pick(cmp_d.columns, "budget_max", "budget")
        c_stat = pick(cmp_d.columns, "status")
        c_date = pick(cmp_d.columns, "created", "start", "date")
        c_brand = pick(cmp_d.columns, "brand_name", "brand")
        bud_tag = " (max)" if c_bud and "max" in c_bud.lower() else ""
        if c_bud:
            cmp_d[c_bud] = num(cmp_d, c_bud)

        cm_items = [("Total campaigns", f"{len(cmp_d):,}", "from database export")]
        if c_bud:
            b_sum = cmp_d[c_bud].sum()
            b_avg = cmp_d[c_bud].mean() if cmp_d[c_bud].notna().any() else 0
            cm_items.append((f"Total budget{bud_tag}", f"INR {human(b_sum)}",
                             "sum of each campaign's maximum budget" if bud_tag
                             else f"INR {b_sum:,.0f}"))
            cm_items.append((f"Average budget{bud_tag}", f"INR {human(b_avg)}",
                             "per campaign"))
        if collab_df is not None:
            cm_items.append(("Applications", f"{len(collab_df):,}", "influencer applications"))
        kpi_row(cm_items)

        cc1, cc2 = st.columns(2)
        if c_cat:
            cat_n = cmp_d[c_cat].fillna("Unknown").astype(str).value_counts().head(10)
            cat_n = cat_n.reset_index()
            cat_n.columns = ["category", "campaigns"]
            cc1.plotly_chart(style(px.bar(
                cat_n, x="category", y="campaigns", title="Campaigns by category"
            ).update_traces(marker_color=TEAL).update_xaxes(title="")), width="stretch")
        if c_stat:
            stat_n = cmp_d[c_stat].fillna("Unknown").astype(str).value_counts().reset_index()
            stat_n.columns = ["status", "campaigns"]
            cc2.plotly_chart(style(px.pie(
                stat_n, names="status", values="campaigns", hole=0.45,
                title="Campaigns by status")), width="stretch")
        if c_date:
            cmp_d["_month"] = month_series(cmp_d, c_date)
            mt = cmp_d[cmp_d["_month"] != "NaT"].groupby("_month").size().reset_index(
                name="campaigns")
            if len(mt):
                st.plotly_chart(style(px.line(
                    mt, x="_month", y="campaigns", markers=True,
                    title="Campaigns per month"), 340).update_xaxes(title=""),
                    width="stretch")
        if c_bud and c_cat:
            bc = (cmp_d.assign(_c=cmp_d[c_cat].fillna("Unknown").astype(str))
                  .groupby("_c")[c_bud].sum().sort_values(ascending=False).head(10)
                  .reset_index())
            st.plotly_chart(style(px.bar(
                bc, x="_c", y=c_bud, title=f"Total budget{bud_tag} by category"
            ).update_traces(marker_color=AMBER).update_xaxes(title="")
             .update_yaxes(title="Budget (INR)")), width="stretch")
        if c_brand and c_bud:
            bb = (cmp_d.groupby(c_brand)[c_bud].sum().sort_values(ascending=False)
                  .head(10).reset_index())
            st.plotly_chart(style(px.bar(
                bb, x=c_brand, y=c_bud, title=f"Top brands by campaign budget{bud_tag}"
            ).update_traces(marker_color=BLUE).update_xaxes(title="")
             .update_yaxes(title="Budget (INR)")), width="stretch")
        if collab_df is not None:
            c_cs = pick(collab_df.columns, "status")
            if c_cs:
                cs_n = collab_df[c_cs].fillna("Unknown").astype(str).value_counts().reset_index()
                cs_n.columns = ["status", "applications"]
                st.plotly_chart(style(px.bar(
                    cs_n, x="status", y="applications", title="Applications by status"
                ).update_traces(marker_color=TEAL).update_xaxes(title=""), 340),
                    width="stretch")
        with st.expander("Raw campaign data"):
            st.dataframe(camp_df, hide_index=True, width="stretch")


# --------------------------------------------------------- FINANCIAL ANALYTICS
with tabs[7]:
    sec("Financial Analytics", "Built only from real payment records in the project database")
    if tx_df is None:
        awaiting_panel(
            "transactions.csv",
            ["Total transaction value", "Transactions", "Average transaction",
             "Total commission"],
            [("Brand-wise spending", "Top 10 brands by total amount paid."),
             ("Payment status", "Share of paid, pending and failed payments."),
             ("Platform revenue per month", "Commission earned each month "
                                            "(transaction value if no commission column)."),
             ("Transaction value and commission", "Totals and averages across all payments.")],
            [("amount", "Total and average transaction value"),
             ("commission (optional)", "Platform revenue and commission total"),
             ("brand_name", "Brand-wise spending"),
             ("status", "Payment status; only completed payments count as revenue"),
             ("payment_date", "Monthly revenue")])
    else:
        fin = tx_df.copy()
        t_amt = pick(fin.columns, "amount", "value", "total")
        t_com = pick(fin.columns, "commission", "fee")
        t_brand = pick(fin.columns, "brand_name", "brand")
        t_stat = pick(fin.columns, "status")
        t_date = pick(fin.columns, "created", "paid", "date")
        if not t_amt:
            st.error("Could not find an amount column in transactions.csv. "
                     "Columns found: " + ", ".join(map(str, fin.columns)))
        else:
            fin[t_amt] = num(fin, t_amt)
            fin = fin.dropna(subset=[t_amt])
            if t_com:
                fin[t_com] = num(fin, t_com)
            # Only completed payments count as money received.
            # Pending, failed and refunded payments are not revenue.
            if t_stat:
                done = fin[fin[t_stat].astype(str).str.lower().isin(
                    {"completed", "paid", "success", "successful"})]
                basis = f"completed payments only ({len(done):,} of {len(fin):,})"
            else:
                done = fin
                basis = "all payments (no status column found)"
            d_sum = done[t_amt].sum()
            d_avg = done[t_amt].mean() if len(done) else 0
            kpi_row([
                ("Total transaction value", f"INR {human(d_sum)}", f"INR {d_sum:,.0f}"),
                ("Completed payments" if t_stat else "Transactions", f"{len(done):,}",
                 f"of {len(fin):,} total" if t_stat else "from database export"),
                ("Average transaction", f"INR {human(d_avg)}", "per completed payment"
                 if t_stat else "per payment"),
                ("Total commission",
                 f"INR {human(done[t_com].sum())}" if t_com else "-",
                 f"INR {done[t_com].sum():,.0f}" if t_com else "No commission column"),
            ])
            st.caption(f"Totals count {basis}. Pending, failed and refunded payments "
                       "are shown in the status chart but not counted as revenue.")

            fa, fb = st.columns(2)
            if t_brand:
                sp = (done.groupby(t_brand)[t_amt].sum().sort_values(ascending=False)
                      .head(10).reset_index())
                fa.plotly_chart(style(px.bar(
                    sp, x=t_brand, y=t_amt, title="Brand-wise spending (top 10)"
                ).update_traces(marker_color=TEAL).update_xaxes(title="")
                 .update_yaxes(title="INR")), width="stretch")
            if t_stat:
                ps = fin[t_stat].fillna("Unknown").astype(str).value_counts().reset_index()
                ps.columns = ["status", "transactions"]
                fb.plotly_chart(style(px.pie(
                    ps, names="status", values="transactions", hole=0.45,
                    title="Payment status")), width="stretch")
            if t_date:
                rev_col = t_com or t_amt
                rev_label = ("Platform revenue (commission)" if t_com
                             else "Transaction value")
                rm = pd.DataFrame()
                if len(done):
                    done = done.assign(_month=month_series(done, t_date))
                    rm = done[done["_month"] != "NaT"].groupby("_month")[rev_col].sum(
                    ).reset_index()
                if len(rm):
                    st.plotly_chart(style(px.bar(
                        rm, x="_month", y=rev_col, title=f"{rev_label} per month"
                    ).update_traces(marker_color=CORAL).update_xaxes(title="")
                     .update_yaxes(title="INR"), 360), width="stretch")
            with st.expander("Raw transaction data"):
                st.dataframe(tx_df, hide_index=True, width="stretch")


# ================================================================ 4 ASK AI (chatbot)
import difflib

MLABEL = {"followers": "Followers", "engagement": "Engagement",
          "er": "Engagement rate %", "collab_score": "Collab score"}
METRICS = {"followers": FOLL, "engagement": ENG, "er": "er", "collab_score": "collab_score"}
GROUPS = {"niche": "niche_", "country": "country_", "tier": "tier"}


def _base():
    return f if st.session_state.get("chat_scope") else df


def _fdf(a):
    d = _base()
    if a.get("niche"):
        d = d[d["niche_"].str.contains(str(a["niche"]), case=False, na=False, regex=False)]
    if a.get("country"):
        d = d[d["country_"].str.contains(str(a["country"]), case=False, na=False, regex=False)]
    if a.get("tier"):
        t = str(a["tier"]).lower().split()[0]
        d = d[d["tier"].str.lower().str.startswith(t)]
    if a.get("min_followers") is not None:
        d = d[d[FOLL] >= float(a["min_followers"])]
    if a.get("max_followers") is not None:
        d = d[d[FOLL] <= float(a["max_followers"])]
    if a.get("min_er") is not None:
        d = d[d["er"] >= float(a["min_er"])]
    if a.get("names"):
        wanted = [str(n).lower() for n in a["names"]]
        d = d[d[NAME].str.lower().isin(wanted)]
    if a.get("exclude_low_er"):
        d = d[d["flag"] == "✅ OK"]
    return d


def _agg(d, group, metric, agg, min_creators=1, limit=15):
    out = d.groupby(GROUPS[group]).agg(creators=(NAME, "count"),
                                       value=(METRICS[metric], agg)).reset_index()
    out = out[out["creators"] >= min_creators].rename(columns={GROUPS[group]: group})
    if group == "tier":
        out["_o"] = out[group].map({t: i for i, t in enumerate(TIERS)})
        return out.sort_values("_o").drop(columns="_o")
    return out.sort_values("value", ascending=False).head(limit)


def build_chart(kind, d, group="niche", metric="er", agg="mean", title=""):
    if d is None or d.empty:
        return None
    note = ""
    if kind == "pie":
        o = d[GROUPS[group]].value_counts()
        s = o.head(8)
        if len(o) > 8:
            s = pd.concat([s, pd.Series({"Other": o.iloc[8:].sum()})])
        fig = px.pie(names=list(s.index), values=list(s.values), hole=0.45,
                     title=title or f"Creators by {group}",
                     color_discrete_sequence=[TEAL, CORAL, AMBER, BLUE, "#7A8B99",
                                              "#A9C5B8", "#C9BFAA", "#8E5572", "#D9A79A"])
        note = f"Largest share: **{s.index[0]}** ({s.iloc[0] / s.sum() * 100:.0f}%)."
    elif kind == "scatter":
        s = d.sample(min(len(d), 1500), random_state=1)
        fig = px.scatter(s, x=FOLL, y="er", color="tier", log_x=True, hover_name=NAME,
                         color_discrete_map=TIER_COLORS, opacity=0.8,
                         title=title or "Followers vs engagement rate",
                         labels={FOLL: "Followers", "er": "Engagement rate %"})
    elif kind == "histogram":
        col = METRICS[metric]
        big = metric in ("followers", "engagement")
        x = np.log10(d[col].clip(lower=1)) if big else d[col]
        fig = px.histogram(x=x, nbins=30, title=title or f"Distribution of {MLABEL[metric]}",
                           labels={"x": ("log10 " if big else "") + MLABEL[metric]})
        fig.update_traces(marker_color=TEAL)
    elif kind == "top":
        o = d.sort_values(METRICS[metric], ascending=False).head(10)
        fig = px.bar(o, x=METRICS[metric], y=NAME, orientation="h",
                     title=title or f"Top creators by {MLABEL[metric]}",
                     labels={METRICS[metric]: MLABEL[metric], NAME: ""})
        fig.update_traces(marker_color=TEAL).update_yaxes(autorange="reversed")
    else:
        o = _agg(d, group, metric, agg, limit=12)
        if o.empty:
            return None
        fig = px.bar(o, x=group, y="value",
                     title=title or f"{agg.title()} {MLABEL[metric]} by {group}",
                     labels={"value": MLABEL[metric], group: group.title()})
        fig.update_traces(marker_color=TEAL)
        hi, lo = o.sort_values("value").iloc[-1], o.sort_values("value").iloc[0]
        note = (f"Highest: **{hi[group]}** ({hi['value']:.2f}); "
                f"lowest: **{lo[group]}** ({lo['value']:.2f}).")
    fig = style(fig, 420)
    fig.update_layout(meta=note)
    return fig


def clean_svg(s):
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S | re.I)
    s = re.sub(r"<foreignObject.*?</foreignObject>", "", s, flags=re.S | re.I)
    s = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", s, flags=re.I)
    s = re.sub(r"(xlink:)?href\s*=\s*(\"(?!#)[^\"]*\"|'(?!#)[^']*')", "", s, flags=re.I)
    i = s.lower().find("<svg")
    return s[i:] if i >= 0 else ""


def run_tool(name, a, ctx):
    try:
        if name == "query_creators":
            d = _fdf(a).sort_values(METRICS.get(a.get("sort_by", "collab_score"), "collab_score"),
                                    ascending=bool(a.get("ascending", False)))
            res = d.head(max(1, min(int(a.get("limit", 5)), 25)))
            ctx["table"] = res
            rows = [{"name": r[NAME], "niche": r["niche_"], "country": r["country_"],
                     "tier": r["tier"], "followers": int(r[FOLL]),
                     "engagement": int(r[ENG]),
                     "engagement_rate_pct": round(float(r["er"]), 2),
                     "collab_score": float(r["collab_score"]),
                     "audience_check": "OK" if r["flag"] == "✅ OK" else "Low ER"}
                    for _, r in res.iterrows()]
            return json.dumps({"total_matches": int(len(d)), "returned": len(rows),
                               "creators": rows})
        if name == "aggregate":
            d = _fdf(a)
            o = _agg(d, a.get("group_by", "niche"), a.get("metric", "er"),
                     a.get("agg", "mean"), int(a.get("min_creators", 1)),
                     max(1, min(int(a.get("limit", 15)), 40)))
            o["value"] = o["value"].round(2)
            return json.dumps({"rows": o.to_dict("records"), "filtered_creators": int(len(d))})
        if name == "make_chart":
            fig = build_chart(a.get("chart_type", "bar"), _fdf(a), a.get("group_by", "niche"),
                              a.get("metric", "er"), a.get("agg", "mean"), a.get("title", ""))
            if fig is None:
                return "No creators match these filters, so no chart was made."
            ctx["figs"].append(fig)
            return "Chart rendered for the user. " + str(fig.layout.meta or "")
        if name == "draw_svg":
            svg = clean_svg(a.get("svg", ""))
            if not svg:
                return "Invalid SVG: it must start with <svg."
            ctx["svgs"].append((a.get("title", ""), svg))
            return "Image rendered for the user."
        return f"Unknown tool: {name}"
    except Exception as e:
        return f"Tool error: {e}"


FILTERS = {
    "niche": {"type": "string", "description": "Niche name or part of it, e.g. 'fashion'"},
    "country": {"type": "string", "description": "Country name or part of it"},
    "tier": {"type": "string", "enum": ["nano", "micro", "mid", "macro", "mega"]},
    "min_followers": {"type": "number"}, "max_followers": {"type": "number"},
    "min_er": {"type": "number", "description": "Minimum engagement rate in percent"},
    "names": {"type": "array", "items": {"type": "string"},
              "description": "Exact influencer usernames"},
    "exclude_low_er": {"type": "boolean"},
}
TOOLS = [
    {"name": "query_creators",
     "description": "List creators from the dataset with optional filters, sorted and limited. "
                    "Use this for rankings, lookups, comparisons and recommendations.",
     "input_schema": {"type": "object", "properties": {
         **FILTERS,
         "sort_by": {"type": "string", "enum": list(METRICS)},
         "ascending": {"type": "boolean"},
         "limit": {"type": "integer", "description": "1 to 25"}}}},
    {"name": "aggregate",
     "description": "Group the (optionally filtered) dataset and compute count/mean/median/sum "
                    "of a metric per niche, country or tier.",
     "input_schema": {"type": "object", "properties": {
         **FILTERS,
         "group_by": {"type": "string", "enum": list(GROUPS)},
         "metric": {"type": "string", "enum": list(METRICS)},
         "agg": {"type": "string", "enum": ["mean", "median", "sum", "count"]},
         "min_creators": {"type": "integer"}, "limit": {"type": "integer"}},
         "required": ["group_by", "metric", "agg"]}},
    {"name": "make_chart",
     "description": "Render a chart of the (optionally filtered) dataset in the chat.",
     "input_schema": {"type": "object", "properties": {
         **FILTERS,
         "chart_type": {"type": "string", "enum": ["bar", "pie", "scatter", "histogram"]},
         "group_by": {"type": "string", "enum": list(GROUPS)},
         "metric": {"type": "string", "enum": list(METRICS)},
         "agg": {"type": "string", "enum": ["mean", "median", "sum", "count"]},
         "title": {"type": "string"}}, "required": ["chart_type"]}},
    {"name": "draw_svg",
     "description": "Render an SVG image in the chat: diagrams, flowcharts, roadmaps, "
                    "infographics, mind maps, banners, logos, illustrations.",
     "input_schema": {"type": "object", "properties": {
         "title": {"type": "string"},
         "svg": {"type": "string", "description": "Complete self-contained <svg> markup"}},
         "required": ["svg"]}},
]


def _gem_schema(s):
    if not isinstance(s, dict):
        return s
    out = {}
    for k, v in s.items():
        if k == "type":
            out[k] = str(v).upper()
        elif k == "properties":
            out[k] = {pk: _gem_schema(pv) for pk, pv in v.items()}
        elif k == "items":
            out[k] = _gem_schema(v)
        elif k in ("description", "enum", "required"):
            out[k] = v
    return out


GEM_TOOLS = [{"functionDeclarations": [
    {"name": t["name"], "description": t["description"],
     "parameters": _gem_schema(t["input_schema"])} for t in TOOLS]}]


def system_prompt():
    d = _base()
    scope = ("the dashboard's currently filtered view" if st.session_state.get("chat_scope")
             else "the full dataset")
    top_n = ", ".join(f"{k} ({v})" for k, v in d["niche_"].value_counts().head(25).items())
    top_c = ", ".join(f"{k} ({v})" for k, v in d["country_"].value_counts().head(15).items())
    return f"""You are "CollabConnect AI", the in-app analyst and creative partner for CollabConnect, a platform where brands find and hire Instagram influencers.

DATASET (already loaded; reach it only through tools). Scope: {scope}.
- {len(d):,} creators. Followers range {human(d[FOLL].min())} to {human(d[FOLL].max())}. Median engagement rate {d['er'].median():.2f}%.
- Niches (count): {top_n}
- Countries (count): {top_c}
- Tiers: Nano <10K, Micro 10K-100K, Mid 100K-500K, Macro 500K-1M, Mega 1M+.
- Engagement rate (ER) = engagement / followers x 100. Collab score (0-100) = 50% ER rank + 30% engagement-volume rank + 20% reach rank. "Low ER" = bottom 10% ER within the creator's tier.
- The dataset is a single snapshot: it has NO dates, so it cannot show growth or trends over time. Say so plainly and offer the closest honest view (for example how ER or collab score differs by follower tier).

HOW TO WORK
1. Anything about the dataset: ALWAYS use the tools. Never invent, estimate or recall numbers. Quote tool numbers exactly. If a tool returns nothing, say so and suggest a looser query.
2. Everything else (influencer-marketing strategy, campaign ideas, captions, pricing logic, college project help, coding, explanations, general questions): answer from your own knowledge as a sharp, friendly expert. Say clearly when something is general advice rather than from the dataset.
3. Visuals. For data charts use make_chart. For diagrams, flowcharts, campaign roadmaps, infographics, mind maps, banners and logos use draw_svg: self-contained SVG, viewBox "0 0 800 450", no scripts, no external images, text 14px or larger, palette teal #0B6E4F, coral #E4572E, amber #F2A900, ink #17212B, background #F5F1EA, tidy spacing and alignment. You cannot create photographs; if asked, say so and offer an SVG illustration or a ready-to-paste prompt for an image generator.
4. Style. Lead with the answer. Be concise and well structured: short sections, bullets, and markdown tables when they help. No filler. Reply in the user's language (English, Hindi, Marathi or Hinglish). The user may make typos; infer what they meant.
5. Honesty. The data is a snapshot of Instagram creators. A Low ER flag is a signal to verify, not proof of fake followers. Never promise results, sales or prices.
6. Safety. Do not help with harassment, scams, buying fake engagement, or invading anyone's privacy."""


def _hist(kind):
    h = st.session_state.api_hist
    if kind == "claude":
        return [{"role": m["role"], "content": m["text"]} for m in h]
    return [{"role": "user" if m["role"] == "user" else "model",
             "parts": [{"text": m["text"]}]} for m in h]


def claude_loop(q):
    key, model = get_key(), model_name()
    msgs = _hist("claude") + [{"role": "user", "content": q}]
    ctx = {"table": None, "figs": [], "svgs": []}
    final = ""
    for _ in range(6):
        r = requests.post(API_URL, timeout=90, headers={
            "x-api-key": key, "anthropic-version": "2023-06-01",
            "content-type": "application/json"},
            json={"model": model, "max_tokens": 2500, "system": system_prompt(),
                  "tools": TOOLS, "messages": msgs})
        if r.status_code != 200:
            try:
                msg = r.json()["error"]["message"]
            except Exception:
                msg = r.text[:200]
            raise RuntimeError(f"{r.status_code}: {msg}")
        data = r.json()
        blocks = data["content"]
        msgs.append({"role": "assistant", "content": blocks})
        if data.get("stop_reason") != "tool_use":
            final = "".join(b.get("text", "") for b in blocks if b.get("type") == "text")
            break
        msgs.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b["id"],
             "content": run_tool(b["name"], b.get("input", {}), ctx)}
            for b in blocks if b.get("type") == "tool_use"]})
    return final, ctx


def gemini_loop(q):
    key, model = get_key(), model_name()
    contents = _hist("gemini") + [{"role": "user", "parts": [{"text": q}]}]
    ctx = {"table": None, "figs": [], "svgs": []}
    final = ""
    for _ in range(6):
        r = requests.post(f"{GEM_URL}/models/{model}:generateContent", timeout=90,
                          headers={"x-goog-api-key": key, "content-type": "application/json"},
                          json={"systemInstruction": {"parts": [{"text": system_prompt()}]},
                                "contents": contents, "tools": GEM_TOOLS,
                                "generationConfig": {"maxOutputTokens": 2500}})
        if r.status_code != 200:
            try:
                msg = r.json()["error"]["message"]
            except Exception:
                msg = r.text[:200]
            if r.status_code == 429:
                msg = "Free-tier limit reached. Wait a minute and try again. " + msg
            raise RuntimeError(f"{r.status_code}: {msg}")
        cands = r.json().get("candidates") or []
        if not cands:
            raise RuntimeError("The model returned no answer (it may have been blocked). "
                               "Try rephrasing.")
        parts = (cands[0].get("content") or {}).get("parts", [])
        contents.append({"role": "model", "parts": parts})
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        if not calls:
            final = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            break
        contents.append({"role": "user", "parts": [
            {"functionResponse": {"name": c["name"], "response": {
                "result": run_tool(c["name"], c.get("args", {}), ctx)}}} for c in calls]})
    return final, ctx


def agent_answer(q):
    p = provider()
    final, ctx = claude_loop(q) if p == "claude" else gemini_loop(q)
    st.session_state.api_hist = (st.session_state.api_hist + [
        {"role": "user", "text": q},
        {"role": "assistant", "text": final or "(done)"}])[-16:]
    return final, ctx


# ----------------------------------------------------------------- local engine
BASE_VOCAB = {
    "graph", "chart", "plot", "visualize", "visualise", "diagram", "pie", "histogram",
    "distribution", "scatter", "average", "median", "total", "count", "compare",
    "recommend", "suggest", "hidden", "gems", "risky", "engagement", "followers",
    "influencers", "creators", "creator", "influencer", "country", "countries", "niche",
    "niches", "category", "categories", "tier", "tiers", "collab", "score", "rate",
    "rates", "growth", "growing", "trend", "trends", "overview", "summary", "dataset",
    "brand", "campaign", "reach", "awareness", "highest", "lowest", "best", "top",
    "show", "list", "explain", "hello", "kind", "types"}
CHART_WORDS = {"chart", "graph", "plot", "visualize", "visualise", "diagram", "pie",
               "histogram", "distribution", "scatter", "figure"}
TIME_WORDS = {"growth", "growing", "grow", "grows", "trend", "trends", "trending",
              "timeline", "monthly", "yearly", "daily", "weekly", "increase", "increasing",
              "forecast", "history", "historical"}
STAT_WORDS = {"average", "avg", "mean", "median", "total", "sum", "combined", "count", "number"}
POOL = ["Chart average engagement rate by niche", "Pie chart of creators by country",
        "Show hidden gems", "Which creators are risky?", "Median collab score by tier",
        "Scatter plot of followers vs engagement rate",
        "Recommend creators for a fitness brand focused on engagement",
        "Give me an overview of the dataset"]


def normalize(q):
    names = set(df[NAME].str.lower())
    vocab = set(BASE_VOCAB)
    for v in list(df["niche_"].unique()) + list(df["country_"].unique()):
        vocab |= {t for t in re.findall(r"[a-z]+", v.lower()) if len(t) >= 4}
    vlist = sorted(vocab)

    def fix(m):
        w = m.group(0)
        lw = w.lower()
        if lw in names or lw in vocab:
            return w
        c = difflib.get_close_matches(lw, vlist, n=1, cutoff=0.8)
        return c[0] if c else w
    return re.sub(r"[A-Za-z]{4,}", fix, q)


def with_context(q):
    ql = q.lower().strip()
    last = st.session_state.get("last_q")
    pat = r"^(and|also|what about|how about|now|then|only|same)\b"
    if last and re.match(pat, ql):
        return last + " " + re.sub(pat, "", ql).strip()
    return q


def find_names(ql):
    toks = {t.strip(".") for t in re.findall(r"[\w.]+", ql)}
    hits = [n for n in df[NAME] if len(n) >= 3 and n.lower() in toks]
    return sorted(hits, key=lambda n: ql.find(n.lower()))


def suggestions(q, k=3):
    cand = [p for p in POOL if p.lower() != q.lower().strip()]
    s = len(q) % len(cand)
    return (cand[s:] + cand[:s])[:k]


def sort_choice(ql):
    if re.search(r"by followers|most followed|most followers|highest followers|lowest followers|least followers|fewest followers|smallest followers", ql):
        return FOLL, "followers"
    if re.search(r"by (engagement rate|er)\b|highest (engagement rate|er)\b", ql):
        return "er", "engagement rate"
    if re.search(r"by engagement|most engagement|highest engagement", ql):
        return ENG, "engagement volume"
    return "collab_score", "collab score"


GLOSSARY = [
    (r"\bcollab\b|\bscore\b", "**Collab score (0-100)** ranks each creator against the whole "
     "dataset: 50% engagement rate, 30% engagement volume, 20% reach. It rewards creators "
     "whose audience actually responds, not just big accounts."),
    (r"\bgems?\b", "**Hidden gems** are creators in the top 15% for engagement rate within "
     "their own tier whose reach is below the dataset median: good value for brands."),
    (r"\blow er\b|audience check|\brisk|\bfake\b", "**Low ER / Audience check** flags "
     "creators in the bottom 10% for engagement rate within their tier. It is a signal "
     "to verify the audience, not proof of fake followers."),
    (r"engagement rate|\ber\b", "**Engagement rate (ER)** = engagement ÷ followers × 100. "
     "It shows how strongly followers react, so small and large accounts can be compared fairly."),
    (r"\btiers?\b", "**Tiers** group creators by followers: Nano <10K, Micro 10K-100K, "
     "Mid 100K-500K, Macro 500K-1M, Mega 1M+."),
]


def glossary(ql):
    if not re.search(r"\b(what is|what are|what's|explain|meaning|define|calculated|calculate)\b", ql):
        return None
    for pat, text in GLOSSARY:
        if re.search(pat, ql):
            return text
    return None


def overview(d):
    t = d["tier"].value_counts().reindex(TIERS).dropna().astype(int)
    n = d["niche_"].value_counts()
    c = d["country_"].value_counts()
    text = (
        f"**Your dataset at a glance**\n\n"
        f"- **{len(d):,}** creators across **{d['niche_'].nunique()}** niches and "
        f"**{d['country_'].nunique()}** countries\n"
        f"- Combined reach **{human(d[FOLL].sum())}**, median engagement rate "
        f"**{d['er'].median():.2f}%**\n"
        f"- Biggest niches: " + ", ".join(f"{k} ({v})" for k, v in n.head(5).items()) + "\n"
        f"- Tier mix: " + ", ".join(f"{k.split()[0]} {v}" for k, v in t.items()) + "\n"
        f"- Most creators from: " + ", ".join(f"{k} ({v})" for k, v in c.head(3).items()) +
        "\n\nThe data has statistics only, no profile photos (the CSV has no image links), "
        "so here are charts instead.")
    figs = [build_chart("pie", d, "tier"), build_chart("bar", d, "niche", "followers", "count")]
    return text, [x for x in figs if x is not None]


def local_chart(ql, words, base_q, n_top, has_top):
    sub, chips = nl_search(base_q, _base())
    desc = f" ({', '.join(chips)})" if chips else ""
    if sub.empty:
        return "No creators match that filter, so there is nothing to chart.", None
    kind = ("pie" if "pie" in words else "histogram" if words & {"histogram", "distribution"}
            else "scatter" if "scatter" in words else "bar")
    explicit = bool(words & {"country", "countries", "tier", "tiers", "niche", "niches",
                             "category", "categories"})
    group = ("country" if words & {"country", "countries"} else
             "tier" if words & {"tier", "tiers"} else "niche")
    metric = ("collab_score" if words & {"collab", "score", "collaboration"} else
              "followers" if words & {"followers", "reach"} else
              "engagement" if "engagement" in words and not words & {"rate", "rates", "er"}
              else "er")
    agg = ("sum" if words & {"total", "sum"} else "median" if "median" in words
           else "count" if words & {"count", "number", "many"} else "mean")
    if has_top and not explicit and kind == "bar":
        kind = "top"
    fig = build_chart(kind, sub, group, metric, agg)
    note = f"\n\n{fig.layout.meta}" if fig is not None and fig.layout.meta else ""
    return f"Here is your chart{desc}.{note}", fig


def local_answer(q):
    q_eff = with_context(q)
    ql = normalize(q_eff).lower().strip()
    st.session_state["last_q"] = q_eff
    words = set(re.findall(r"[a-z]+", ql))
    names = find_names(ql)
    nm = re.search(r"top\s*(\d+)", ql)
    n_top = min(int(nm.group(1)), 20) if nm else 5
    base_q = re.sub(r"top\s*\d+", "", ql)
    B = _base()

    def out(text, table=None, figs=None):
        return {"text": text, "table": table, "figs": figs or [], "svgs": [],
                "suggest": suggestions(q)}

    if words & {"hello", "hi", "hey", "hii", "namaste", "namaskar"} and len(words) <= 4:
        return out("Hello! Ask me about creators, niches, countries or brands, or say "
                   "**overview** to see what is in your data.")
    if ("what can you do" in ql or "help" in words or "capabilities" in words):
        return out("In basic mode I can: rank creators, compute averages/totals/counts, "
                   "compare creators, recommend creators for a brand, find hidden gems and "
                   "risky profiles, explain metrics, and draw charts. Paste a free Gemini "
                   "key (or a Claude key) in AI settings for open-ended questions and diagrams.")
    g = glossary(ql)
    if g:
        return out(g)
    if (words & {"overview", "summary", "summarize", "summarise", "describe"}
            or "what data" in ql or "kind of" in ql or "types of" in ql
            or "what kind" in ql or "dataset" in words):
        text, figs = overview(B)
        return out(text, None, figs)
    if words & TIME_WORDS:
        d = B
        fig = build_chart("bar", d, "tier", "collab_score", "median",
                          "Median collab score by follower tier")
        return out("This dataset is a single snapshot with no dates, so I cannot plot "
                   "growth over time without making numbers up. The closest honest view is "
                   "how collab score changes as creators get bigger (by follower tier):"
                   + (f"\n\n{fig.layout.meta}" if fig is not None and fig.layout.meta else ""),
                   None, [fig] if fig is not None else [])

    if len(names) >= 2:
        sub = df.set_index(NAME).loc[names[:4]].reset_index()
        be, bf = sub.loc[sub["er"].idxmax()], sub.loc[sub[FOLL].idxmax()]
        fig = style(px.bar(sub, x=NAME, y="er", title="Engagement rate % (compared)")
                    .update_traces(marker_color=TEAL), 360)
        return out(f"**{be[NAME]}** has the best engagement rate ({be['er']:.2f}%), while "
                   f"**{bf[NAME]}** has the biggest reach ({human(bf[FOLL])} followers).",
                   sub, [fig])
    if len(names) == 1:
        r = df[df[NAME] == names[0]].iloc[0]
        return out(f"**{r[NAME]}** is a {r['tier'].split()[0]}-tier creator in {r['niche_']} "
                   f"({r['country_']}) with {human(r[FOLL])} followers and a {r['er']:.2f}% "
                   f"engagement rate. {verdict(r)} Collab score: **{r['collab_score']:.0f}/100**.",
                   df[df[NAME] == names[0]])

    if words & CHART_WORDS:
        text, fig = local_chart(ql, words, base_q, n_top, bool(nm))
        return out(text, None, [fig] if fig is not None else [])

    if words & STAT_WORDS or "how many" in ql:
        sub, chips = nl_search(base_q, B)
        desc = ", ".join(chips) if chips else "all creators"
        if sub.empty:
            return out("No creators match that filter.")
        if "how many" in ql or words & {"count", "number"}:
            return out(f"**{len(sub):,}** creators match ({desc}).")
        if "engagement rate" in ql or words & {"er"} or "rate" in words:
            col, label, kind = "er", "engagement rate", "pct"
        elif words & {"followers", "reach"}:
            col, label, kind = FOLL, "followers", "num"
        elif "engagement" in words:
            col, label, kind = ENG, "engagement", "num"
        elif "collab" in words or "score" in words:
            col, label, kind = "collab_score", "collab score", "score"
        else:
            col, label, kind = "er", "engagement rate", "pct"
        if words & {"total", "sum", "combined"}:
            val, how = sub[col].sum(), "Total"
        elif "median" in words:
            val, how = sub[col].median(), "Median"
        else:
            val, how = sub[col].mean(), "Average"
        shown = f"{val:.2f}%" if kind == "pct" else f"{val:.1f}" if kind == "score" else human(val)
        return out(f"{how} {label} ({desc}): **{shown}** across {len(sub):,} creators.")

    if words & {"gem", "gems", "undervalued"}:
        sub, _ = nl_search(base_q, B)
        gm = sub[(sub["er_pct"] >= 0.85) & (sub[FOLL] <= df[FOLL].median())]
        gm = gm.sort_values("collab_score", ascending=False).head(n_top)
        if gm.empty:
            return out("No hidden gems found for that filter.")
        return out(f"{len(gm)} hidden gems: top 15% engagement in their tier, "
                   f"below-median reach.", gm)

    if words & {"risky", "risk", "fake", "suspicious"} or "low engagement" in ql:
        sub, _ = nl_search(base_q, B)
        rk = sub[sub["flag"] != "✅ OK"].sort_values("er").head(n_top)
        if rk.empty:
            return out("No low-engagement profiles for that filter.")
        return out("These creators have unusually low engagement for their tier. That does "
                   "not prove anything, but verify their audience before a collab.", rk)

    if words & {"recommend", "suggest", "brand", "campaign"} or "best for" in ql \
            or "who should" in ql:
        sub, chips = nl_search(base_q, B)
        sub = sub[sub["flag"] == "✅ OK"]
        if sub.empty:
            return out("I could not find a suitable creator. Try naming a niche.")
        if words & {"reach", "awareness"}:
            w, goal = (0.6, 0.15, 0.25), "reach"
        elif "engagement" in words:
            w, goal = (0.1, 0.6, 0.3), "engagement"
        else:
            w, goal = (0.3, 0.4, 0.3), "balanced results"
        sub = sub.copy()
        sub["match"] = 100 * (w[0] * sub["r_foll"] + w[1] * sub["r_er"] + w[2] * sub["r_eng"])
        res = sub.sort_values("match", ascending=False).head(n_top)
        desc = ", ".join(chips) if chips else "all niches"
        return out(f"My top {len(res)} picks for {goal} ({desc}):", res)

    if words & {"top", "best", "most", "highest", "lowest", "least", "show", "list",
                "find", "who", "which"}:
        sub, chips = nl_search(base_q, B)
        if sub.empty:
            return out("No creators match that filter.")
        col, label = sort_choice(ql)
        asc = bool(words & {"lowest", "least"})
        res = sub.sort_values(col, ascending=asc).head(n_top)
        desc = f" ({', '.join(chips)})" if chips else ""
        return out(f"{'Bottom' if asc else 'Top'} {len(res)} creators{desc}, ranked by {label}:",
                   res)

    close = difflib.get_close_matches(ql, [p.lower() for p in POOL], n=1, cutoff=0.55)
    hint = f"Did you mean **{POOL[[p.lower() for p in POOL].index(close[0])]}**?\n\n" if close else ""
    return out(hint + "I could not match that to something I can compute from your data in "
               "basic mode. Try the suggestions below, or paste a free Gemini key (or a "
               "Claude key) in **AI settings** and I can answer open-ended questions too.")


# ----------------------------------------------------------------- chat state + UI
if "chat" not in st.session_state:
    st.session_state.chat = [{"role": "assistant", "table": None, "figs": [], "svgs": [],
        "suggest": [], "text": "Hi! I am CollabConnect AI. Ask about creators, niches and "
        "brands. With a free Gemini key or a Claude key I can also answer any question and "
        "draw charts and diagrams."}]
if "api_hist" not in st.session_state:
    st.session_state.api_hist = []


def ask(q):
    q = q.strip()
    if not q:
        return
    chat = st.session_state.chat
    chat.append({"role": "user", "text": q, "table": None, "figs": [], "svgs": [], "suggest": []})
    note = ""
    key = get_key()
    if key and provider():
        try:
            txt, ctx = agent_answer(q)
            chat.append({"role": "assistant", "text": txt or "(no answer)",
                         "table": ctx["table"], "figs": ctx["figs"], "svgs": ctx["svgs"],
                         "suggest": []})
            return
        except Exception as e:
            note = f"⚠️ AI request failed: {e}\n\nShowing a basic answer instead.\n\n"
    elif key:
        note = ("⚠️ That key is not recognised. Claude keys start with `sk-ant-` and Google "
                "Gemini keys start with `AIza`. Showing a basic answer instead.\n\n")
    res = local_answer(q)
    res["text"] = note + res["text"]
    chat.append({"role": "assistant", **res})


def clear_chat():
    st.session_state.pop("chat", None)
    st.session_state.api_hist = []
    st.session_state.pop("last_q", None)


with tabs[3]:
    sec("Ask CollabConnect AI", "Chat with your data. Numbers always come from the dataset.")
    with st.expander("⚙️ AI settings (paste a key for full AI mode)", expanded=not get_key()):
        st.text_input("API key (Google Gemini: free, or Claude)", type="password",
                      key="api_key", placeholder="AIza...  or  sk-ant-...")
        prov = provider()
        if get_key() and prov == "claude":
            st.selectbox("Model", CLAUDE_MODELS, key="api_model_claude")
        elif get_key() and prov == "gemini":
            gm = gemini_models(get_key())
            st.selectbox("Model", gm, key="api_model_gemini")
        elif get_key():
            st.error("Not recognised. Claude keys start with sk-ant-, Gemini keys with AIza.")
        st.checkbox("Chatbot only uses the creators currently shown by the dashboard filters",
                    key="chat_scope")
        st.caption("Free key: aistudio.google.com → Get API key (Google's free tier has "
                   "rate limits, and per Google's terms free-tier prompts may be used to "
                   "improve its products, so do not paste private data). Claude keys: "
                   "console.anthropic.com (needs prepaid credit). The key stays in this "
                   "browser session only and is never saved to a file.")
    if get_key() and provider():
        label = "Google Gemini" if provider() == "gemini" else "Claude"
        st.success(f"Full AI mode ON ({label}, {model_name()}): any question, data tools, "
                   "charts and diagrams.")
        examples = ["Top 5 fashion creators in India, with a chart",
                    "Draw a campaign roadmap for a cafe brand launch",
                    "Explain engagement rate like I am new to marketing",
                    "Which niche should a fitness brand pick and why?"]
    else:
        st.info("Basic mode (no valid key): data questions and charts only. "
                "Paste a free Gemini key above to unlock open-ended questions and diagrams.")
        examples = ["Give me an overview of the dataset", "Chart average engagement rate by niche",
                    "Pie chart of creators by country", "Show hidden gems"]
    ec = st.columns(4)
    for c, e in zip(ec, examples):
        c.button(e, on_click=ask, args=(e,), key=f"ex_{e}")
    st.button("Clear chat", on_click=clear_chat, key="clear_chat")

    prompt = st.chat_input("Ask anything about your creators...")
    if prompt:
        with st.spinner("Thinking..."):
            ask(prompt)
    last_i = len(st.session_state.chat) - 1
    for i, m in enumerate(st.session_state.chat):
        with st.chat_message(m["role"]):
            st.markdown(m["text"])
            for j, fg in enumerate(m.get("figs", [])):
                st.plotly_chart(fg, width="stretch", key=f"chat_fig_{i}_{j}")
            for ttl, svg in m.get("svgs", []):
                if ttl:
                    st.caption(ttl)
                try:
                    st.image(svg, width="stretch")
                except TypeError:
                    st.image(svg, use_container_width=True)
            if m.get("table") is not None:
                cols_ = [c for c in SHOW if c in m["table"].columns]
                st.dataframe(m["table"][cols_], column_config=COLS, hide_index=True,
                             width="stretch", key=f"chat_tbl_{i}")
            if i == last_i and m["role"] == "assistant" and m.get("suggest"):
                sc = st.columns(len(m["suggest"]))
                for c, s_ in zip(sc, m["suggest"]):
                    c.button(s_, on_click=ask, args=(s_,), key=f"sg_{i}_{s_}")