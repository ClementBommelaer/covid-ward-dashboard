import base64
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

### ----------------------------------------------------
### 🧠 CONFIGURATION SECTION
### ----------------------------------------------------

# st.set_page_config() defines metadata and layout of your Streamlit app.
# You can set the page title, the emoji/icon, and whether the layout is "wide" or "centered".
st.set_page_config(page_title="COVID Tracker", page_icon="☣️", layout="wide")

APP_DIR = Path(__file__).resolve().parent
DATA = APP_DIR / "src" / "data.csv"
ASSETS = APP_DIR / "assets"
NURGLING_ART = ASSETS / "nurgling.png"
NURGLING_CREDIT_URL = "https://www.deviantart.com/maniakmonkey/art/Nurgling-554751960"

# Simple spiky virus icon (inline SVG) for the chase “prey”
VIRUS_ICON_URI = (
    "data:image/svg+xml,"
    + quote(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
        '<circle cx="24" cy="24" r="10" fill="#2A9D8F"/>'
        '<g stroke="#B8A948" stroke-width="2" stroke-linecap="round">'
        '<line x1="24" y1="5" x2="24" y2="14"/>'
        '<line x1="24" y1="34" x2="24" y2="43"/>'
        '<line x1="5" y1="24" x2="14" y2="24"/>'
        '<line x1="34" y1="24" x2="43" y2="24"/>'
        '<line x1="10.5" y1="10.5" x2="16.8" y2="16.8"/>'
        '<line x1="31.2" y1="31.2" x2="37.5" y2="37.5"/>'
        '<line x1="37.5" y1="10.5" x2="31.2" y2="16.8"/>'
        '<line x1="16.8" y1="31.2" x2="10.5" y2="37.5"/>'
        "</g></svg>"
    )
)


@st.cache_data
def nurgling_data_uri():
    """Local copy of ManiakMonkey's Nurgling (see NURGLING_CREDIT_URL)."""
    return "data:image/png;base64," + base64.b64encode(NURGLING_ART.read_bytes()).decode()

### ----------------------------------------------------
### BRAND COLORS & PLOTLY DEFAULTS
### ----------------------------------------------------
# Between sterile ward and plague palette: clean base, sickly accents
BONE = "#E8ECE6"           # chart labels (not harsh white)
SLATE = "#1A2420"           # deep clinical shadow
TEAL = "#2A9D8F"            # hospital monitor / scrub green
TEAL_DIM = "#1D6B62"
BILE = "#B8A948"            # warning / Nurgle gold-yellow
ROTTEN = "#6B8F4E"          # olive rot (second series)
RUST = "#9B6B5C"            # dried blood / rust (accent)
PALE_MINT = "#A7C4BC"       # grid / soft lines
PALETTE = [TEAL, ROTTEN, BILE, TEAL_DIM, RUST, PALE_MINT]
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = PALETTE
def style_fig(fig, *, margin=None):
    """Ward chart: dark green room, teal data, bile hover."""
    if margin is None:
        margin = dict(l=10, r=10, t=40, b=10)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=BONE),
        margin=margin,
        hoverlabel=dict(bgcolor=SLATE, bordercolor=BILE, font=dict(color=BONE)),
    )
    fig.update_xaxes(showgrid=False, zerolinecolor="rgba(167,196,188,0.25)")
    fig.update_yaxes(gridcolor="rgba(42,157,143,0.20)")
    return fig


def territory_timeline_fig(df, territory_name):
    """Dual cases/deaths line chart with compact markers and legend below title."""
    fig = px.line(
        df,
        x="dateRep",
        y="cases",
        labels={"dateRep": "Date", "cases": "Cases"},
    )
    fig.update_traces(
        name="Cases",
        mode="lines+markers",
        line=dict(color=TEAL, width=2),
        marker=dict(size=4, color=TEAL, line=dict(width=0)),
    )
    fig.add_scatter(
        x=df["dateRep"],
        y=df["deaths"],
        mode="lines+markers",
        name="Deaths",
        line=dict(color=RUST, width=2),
        marker=dict(size=4, color=RUST, line=dict(width=0)),
    )
    fig.update_layout(
        title=dict(text=territory_name, x=0, xanchor="left"),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=10, r=10, t=48, b=72),
    )
    return fig


### ----------------------------------------------------
### 💅 CUSTOM CSS
### ----------------------------------------------------

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Source+Sans+3:wght@400;600;700&display=swap');

    /* Ward of Contagion — hospital slate + plague glow */
    .stApp {
        position: relative;
        font-family: "Source Sans 3", system-ui, sans-serif;
        background:
            radial-gradient(circle at 8% 12%, rgba(42,157,143,0.18), transparent 42%),
            radial-gradient(circle at 92% 8%, rgba(107,143,78,0.14), transparent 38%),
            radial-gradient(circle at 50% 100%, rgba(184,169,72,0.08), transparent 45%),
            #121A16;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMain"] .block-container {
        position: relative;
        z-index: 2;
        color: #E8ECE6;
    }
    [data-testid="stMain"] .stMarkdown,
    [data-testid="stMain"] .stMarkdown p,
    [data-testid="stMain"] .stCaption,
    [data-testid="stMain"] label {
        color: #DDE5E0 !important;
    }

    /* Hero — triage banner */
    .hero {
        padding: 2.2rem 2.5rem;
        border-radius: 20px;
        background: linear-gradient(125deg, #1D6B62 0%, #2A9D8F 35%, #6B8F4E 70%, #1A2420 120%);
        box-shadow: 0 18px 48px rgba(26,36,32,0.65), inset 0 1px 0 rgba(232,236,230,0.12);
        margin-bottom: 1.5rem;
        border: 1px solid rgba(42,157,143,0.35);
    }
    .hero .badge {
        display: inline-block;
        background: rgba(26,36,32,0.45);
        border: 1px solid rgba(184,169,72,0.55);
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #E8ECE6;
        font-family: "Cinzel", serif;
    }
    .hero .badge::before {
        content: "☣ ";
    }
    .hero h1 {
        font-family: "Cinzel", serif;
        color: #E8ECE6;
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0.6rem 0 0.4rem 0;
        padding: 0;
        text-shadow: 0 2px 12px rgba(0,0,0,0.35);
    }
    .hero h1::before {
        content: "⚕ ";
        font-size: 0.85em;
        opacity: 0.9;
    }
    .hero p {
        color: rgba(232,236,230,0.88);
        font-size: 1.05rem;
        max-width: 760px;
        margin: 0;
        line-height: 1.55;
    }

    /* Section titles (Streamlit subheaders use h2) */
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3 {
        font-family: "Cinzel", serif !important;
        font-weight: 700 !important;
        color: #A7C4BC !important;
        border-left: 5px solid #B8A948;
        padding-left: 0.85rem !important;
        margin-top: 1.5rem !important;
    }

    /* KPI cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(42,157,143,0.22), rgba(107,143,78,0.12));
        border: 1px solid rgba(42,157,143,0.4);
        border-radius: 16px;
        padding: 18px 22px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.3);
        transition: transform .15s ease, border-color .15s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        border-color: #B8A948;
    }
    [data-testid="stMetricLabel"] p {
        color: #A7C4BC !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-size: 0.78rem !important;
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] p::before {
        content: "▸ ";
        color: #2A9D8F;
    }
    [data-testid="stMetricValue"] {
        color: #E8ECE6 !important;
        font-weight: 800;
        font-size: 1.75rem !important;
    }

    /* Sidebar — quarantine panel */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1A2420 0%, #0E1411 100%);
        border-right: 1px solid rgba(107,143,78,0.3);
    }
    [data-testid="stSidebar"] > div:first-child {
        background: transparent;
    }
    [data-testid="stSidebar"] a {
        color: #A7C4BC !important;
        text-decoration: none;
    }
    [data-testid="stSidebar"] a:hover {
        color: #B8A948 !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-family: "Cinzel", serif !important;
        color: #E8ECE6 !important;
    }
    [data-testid="stSidebar"] h2::before {
        content: "🏥 ";
        font-family: "Segoe UI Emoji", sans-serif;
    }

    /* Buttons */
    .stButton > button,
    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(90deg, #2A9D8F, #1D6B62);
        color: #E8ECE6;
        border: 1px solid rgba(184,169,72,0.45);
        border-radius: 12px;
        font-weight: 700;
        font-family: "Source Sans 3", sans-serif;
        padding: 0.5rem 1.6rem;
        transition: box-shadow .15s ease, transform .15s ease;
    }
    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        box-shadow: 0 0 20px rgba(184,169,72,0.35);
        transform: translateY(-1px);
        color: #E8ECE6;
        border-color: #B8A948;
    }

    /* Expander & forms */
    [data-testid="stExpander"] {
        border: 1px solid rgba(42,157,143,0.35);
        border-radius: 14px;
        background: rgba(42,157,143,0.06);
    }
    [data-testid="stForm"] {
        border: 1px solid rgba(155,107,92,0.4);
        border-radius: 16px;
        background: rgba(107,143,78,0.05);
    }

    /* Card titles (HTML you control) */
    .card-title {
        font-family: "Cinzel", serif;
        font-weight: 700;
        font-size: 1.05rem;
        color: #E8ECE6;
        margin-bottom: 0.5rem;
    }
    .card-title span {
        background: linear-gradient(90deg, #2A9D8F, #6B8F4E);
        color: #121A16;
        border-radius: 8px;
        padding: 2px 9px;
        margin-right: 6px;
        font-size: 0.85rem;
        font-family: "Segoe UI Emoji", "Source Sans 3", sans-serif;
    }

    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, #2A9D8F, #6B8F4E, #B8A948);
        opacity: 0.55;
    }

    .footer {
        text-align: center;
        padding: 1.5rem;
        color: #A7C4BC;
        font-size: 0.92rem;
        font-family: "Source Sans 3", sans-serif;
    }
    .footer::before {
        content: "☣ ";
        color: #B8A948;
    }
    .footer a {
        color: #2A9D8F !important;
        font-weight: 600;
    }

    /* Nurglings chasing viruses — ~22s crossing, ~78s pause (100s loop) */
    .plague-chase-overlay {
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
        background: transparent;
    }
    .chase-lane {
        position: absolute;
        left: 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        white-space: nowrap;
        filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.5));
        opacity: 0;
        will-change: transform;
        animation: nurgling-chase 100s linear infinite;
    }
    .chase-lane .prey {
        display: inline-flex;
        align-items: center;
        gap: 0.2rem;
        animation: prey-wobble 0.35s ease-in-out infinite alternate;
    }
    .chase-lane .hunters {
        display: inline-flex;
        align-items: flex-end;
        gap: 0;
        margin-left: 0.15rem;
    }
    .chase-virus {
        height: 2rem;
        width: 2rem;
        flex-shrink: 0;
    }
    .chase-nurgling {
        height: 3.25rem;
        width: auto;
        margin-left: -0.65rem;
        flex-shrink: 0;
        animation: hunter-bounce 0.55s ease-in-out infinite alternate;
    }
    .chase-lane .hunters .chase-nurgling:nth-child(2) {
        animation-delay: 0.12s;
        height: 3rem;
    }
    .chase-lane .hunters .chase-nurgling:nth-child(3) {
        animation-delay: 0.24s;
        height: 2.75rem;
    }
    .chase-lane--high { top: 12%; animation-delay: 0s; }
    .chase-lane--mid { top: 48%; animation-delay: 33s; }
    .chase-lane--low { top: 78%; animation-delay: 66s; }
    .chase-lane--mid .chase-nurgling { height: 2.85rem; }
    .chase-lane--low .chase-nurgling { height: 2.5rem; }

    @keyframes nurgling-chase {
        0%, 77% { transform: translateX(-22vw); opacity: 0; }
        78% { transform: translateX(-22vw); opacity: 0.75; }
        100% { transform: translateX(115vw); opacity: 0.75; }
    }
    @keyframes prey-wobble {
        from { transform: translateY(-2px) rotate(-6deg); }
        to { transform: translateY(2px) rotate(6deg); }
    }
    @keyframes hunter-bounce {
        from { transform: translateY(0) scale(1); }
        to { transform: translateY(3px) scale(1.05); }
    }

    @media (prefers-reduced-motion: reduce) {
        .chase-lane { animation: none !important; opacity: 0 !important; }
    }
</style>
""",
    unsafe_allow_html=True,
)

### ----------------------------------------------------
### 🎨 APP HEADER
### ----------------------------------------------------

# A custom HTML hero banner instead of a plain st.title()
st.markdown(
    """
<div class="hero">
    <div class="badge">ECDC SURVEILLANCE</div>
    <h1>COVID Tracker</h1>
    <p>
        You’re at the ward desk. Each chart is a day-by-day tally of reported cases and deaths,
        country by country. Begin with the wide view, then narrow to one territory and a date
        range you care about. When two lines look alike, ask what was being tested that week—and
        what wasn’t.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

with st.expander("⏯️ New to COVID data? ECDC explains the datasets (~36 min)"):
    # Official EU webinar on ECDC COVID surveillance + downloadable data
    st.video("https://www.youtube.com/watch?v=JIy6NO7QRQM")

### ----------------------------------------------------
### 📦 LOAD DATA
### ----------------------------------------------------


# @st.cache_data is a Streamlit decorator that caches function results.
# When you reload the app, data is read from the cache instead of reloading from the source.
@st.cache_data
def load_data():
    data = pd.read_csv(DATA)
    data["dateRep"] = pd.to_datetime(data["dateRep"], format="%d/%m/%Y")
    data["cases"] = pd.to_numeric(data["cases"], errors="coerce").fillna(0).astype(int)
    data["deaths"] = pd.to_numeric(data["deaths"], errors="coerce").fillna(0).astype(int)
    return data

with st.spinner("Opening the ward chart…"):
    data = load_data()

### ----------------------------------------------------
### 💳 KPI CARDS
### ----------------------------------------------------

# Counts in this loaded slice (not global all-time EU totals — fine for a demo extract)
total_cases = int(data["cases"].sum())
total_deaths = int(data["deaths"].sum())
n_rows = len(data)
n_territories = data["countriesAndTerritories"].nunique()

# Case fatality in this slice only (avoid div-by-zero)
cfr = (total_deaths / total_cases * 100) if total_cases > 0 else 0.0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("☣ Cases (this extract)", f"{total_cases:,}")
kpi2.metric("⚰ Deaths (this extract)", f"{total_deaths:,}")
kpi3.metric("⚕ Fatality ratio", f"{cfr:.2f}%")
kpi4.metric("🌍 Territories", f"{n_territories:,}")

st.caption(
    f"🦠 {n_rows:,} daily reports in memory · compare countries with care (testing & reporting differ)."
)
st.markdown("---")

### ----------------------------------------------------
### 📊 CHART 1 — STREAMLIT LINE (GLOBAL DAILY CASES)
### ----------------------------------------------------

st.subheader("☣ Global daily case pulse", anchor="global-pulse")

st.markdown(
    "Sum of **reported cases** across all territories per day — a fever curve for the whole dataset."
)

daily_global = (
    data.groupby("dateRep", as_index=False)["cases"]
    .sum()
    .sort_values("dateRep")
    .set_index("dateRep")
)

st.line_chart(daily_global, color=TEAL)


### ----------------------------------------------------
### 📈 CHART 2 — PLOTLY BAR (TOP TERRITORIES)
### ----------------------------------------------------

st.subheader("🦠 Heaviest territories (total cases)", anchor="top-territories")

cases_per_country = (
    data.groupby("countriesAndTerritories", as_index=False)["cases"]
    .sum()
    .sort_values("cases", ascending=False)
    .head(15)
)

fig_bar = px.bar(
    cases_per_country,
    x="countriesAndTerritories",
    y="cases",
    color="cases",
    color_continuous_scale=[TEAL_DIM, TEAL, BILE],
    labels={"cases": "Reported cases", "countriesAndTerritories": "Territory"},
    title="Top 15 territories — cumulative reported cases in file",
)
fig_bar.update_coloraxes(showscale=False)
fig_bar.update_layout(xaxis_tickangle=-35)

st.plotly_chart(style_fig(fig_bar), width="stretch")


### ----------------------------------------------------
### 📈 CHART 3 — DEATHS OVER TIME
### ----------------------------------------------------

st.subheader("⚰ Daily deaths across the file", anchor="deaths-over-time")

daily_deaths = (
    data.groupby("dateRep", as_index=False)["deaths"]
    .sum()
    .sort_values("dateRep")
)

fig_deaths = px.area(
    daily_deaths,
    x="dateRep",
    y="deaths",
    labels={"dateRep": "Date", "deaths": "Deaths"},
    title="Reported deaths per day (all territories in this dataset)",
)
fig_deaths.update_traces(
    line=dict(color=RUST, width=1.5),
    fillcolor="rgba(155, 107, 92, 0.35)",
    marker=dict(size=3),
)

st.plotly_chart(style_fig(fig_deaths), width="stretch")


### ----------------------------------------------------
### 🎛️ CHART 4 — COUNTRY: WIDGET + FORM
### ----------------------------------------------------

st.subheader("🏥 Patient file — one territory", anchor="country-inputs")

st.markdown(
    "Pick a territory with a **selectbox** (instant chart), or use the **form** to restrict dates "
    "and compute ward stats on submit."
)

countries = sorted(data["countriesAndTerritories"].dropna().unique())
d_min, d_max = data["dateRep"].min(), data["dateRep"].max()

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown(
        '<div class="card-title"><span>☣</span> Input widget — daily cases</div>',
        unsafe_allow_html=True,
    )

    territory = st.selectbox(
        "Territory under observation",
        countries,
        index=countries.index("France") if "France" in countries else 0,
    )

    country_df = data[data["countriesAndTerritories"] == territory].sort_values("dateRep")
    fig_country = territory_timeline_fig(country_df, territory)
    st.plotly_chart(
        style_fig(fig_country, margin=dict(l=10, r=10, t=48, b=72)),
        width="stretch",
    )


with col2:
    st.markdown(
        '<div class="card-title"><span>⚕</span> Form — period summary</div>',
        unsafe_allow_html=True,
    )

    with st.form("territory_period"):
        country_form = st.selectbox("Territory", countries, key="form_country")
        start_d = st.date_input("From", value=d_min.date())
        end_d = st.date_input("To", value=d_max.date())
        submitted = st.form_submit_button("🔎 Compile ward report")

    if submitted:
        start = pd.to_datetime(start_d)
        end = pd.to_datetime(end_d)
        mask = (
            (data["countriesAndTerritories"] == country_form)
            & (data["dateRep"] >= start)
            & (data["dateRep"] <= end)
        )
        subset = data.loc[mask]

        if subset.empty:
            st.warning("No reports for this territory in that quarantine window.")
        else:
            cases_sum = int(subset["cases"].sum())
            deaths_sum = int(subset["deaths"].sum())
            peak_day = subset.loc[subset["cases"].idxmax(), "dateRep"].strftime("%d %b %Y")
            peak_cases = int(subset["cases"].max())

            m1, m2, m3 = st.columns(3)
            m1.metric("Cases (period)", f"{cases_sum:,}")
            m2.metric("Deaths (period)", f"{deaths_sum:,}")
            m3.metric("Peak daily cases", f"{peak_cases:,}", help=f"On {peak_day}")

            subset = subset.sort_values("dateRep")
            fig_period = territory_timeline_fig(
                subset, f"{country_form} ({start_d:%d %b %Y} – {end_d:%d %b %Y})"
            )
            st.plotly_chart(
                style_fig(fig_period, margin=dict(l=10, r=10, t=48, b=72)),
                width="stretch",
            )


### ----------------------------------------------------
### 🧭 SIDEBAR & FOOTER
### ----------------------------------------------------

st.sidebar.markdown("## 🏥 COVID Ward")
st.sidebar.caption("ECDC surveillance demo")
st.sidebar.markdown(
    """
* ☣ [Global pulse](#global-pulse)
* 🦠 [Top territories](#top-territories)
* ⚰ [Deaths over time](#deaths-over-time)
* 🏥 [Patient file](#country-inputs)
"""
)
st.sidebar.info(
    "This file is a slice of Europe’s 2020–2022 daily COVID reports. "
    "Numbers changed when testing rules changed; use it to spot waves and compare places, "
    "not as a head count for today."
)

st.markdown(
    """
<div class="footer">
    Built by Clément ·
    <a href="https://www.ecdc.europa.eu/en/covid-19/situation" target="_blank">ECDC situation</a>
    · Chase sprite:
    <a href="https://www.deviantart.com/maniakmonkey/art/Nurgling-554751960" target="_blank">Nurgling</a>
    by ManiakMonkey
</div>
""",
    unsafe_allow_html=True,
)

# Overlay last: fixed layer behind main content (z-index 1), no layout takeover
_nurg = nurgling_data_uri()
st.markdown(
    f"""
<div class="plague-chase-overlay" aria-hidden="true">
    <div class="chase-lane chase-lane--high">
        <span class="prey">
            <img class="chase-virus" src="{VIRUS_ICON_URI}" alt="" />
            <img class="chase-virus" src="{VIRUS_ICON_URI}" alt="" />
        </span>
        <span class="hunters">
            <img class="chase-nurgling" src="{_nurg}" alt="" title="Nurgling by ManiakMonkey" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
        </span>
    </div>
    <div class="chase-lane chase-lane--mid">
        <span class="prey">
            <img class="chase-virus" src="{VIRUS_ICON_URI}" alt="" />
        </span>
        <span class="hunters">
            <img class="chase-nurgling" src="{_nurg}" alt="" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
        </span>
    </div>
    <div class="chase-lane chase-lane--low">
        <span class="prey">
            <img class="chase-virus" src="{VIRUS_ICON_URI}" alt="" />
        </span>
        <span class="hunters">
            <img class="chase-nurgling" src="{_nurg}" alt="" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
            <img class="chase-nurgling" src="{_nurg}" alt="" />
        </span>
    </div>
</div>
""",
    unsafe_allow_html=True,
)