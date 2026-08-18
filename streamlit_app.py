"""Phase 7: Streamlit Cloud deployment entrypoint."""

import os
import streamlit as st
from pathlib import Path

# Airbnb-inspired custom styling (brand color #D94148, rounded cards, soft shadows)
AIRBNB_CSS = """
<style>
    :root {
        --brand: #D94148;
        --brand-dark: #B83339;
        --brand-soft: #FCE9EA;
        --bg: #ffffff;
        --bg-soft: #f7f7f7;
        --text: #222222;
        --muted: #717171;
        --border: #ebebeb;
        --shadow: 0 2px 8px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
        --shadow-hover: 0 6px 20px rgba(0,0,0,0.10);
        --radius: 16px;
        --radius-sm: 10px;
    }

    html, body, [data-testid="stAppViewContainer"] {
        font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
            Roboto, Helvetica, Arial, sans-serif !important;
        background-color: var(--bg-soft) !important;
    }

    [data-testid="stAppViewContainer"] > .main {
        background-color: var(--bg-soft) !important;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }

    h1, h2, h3, h4, .stTitle {
        color: var(--text) !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em;
    }

    /* Cards / bordered containers */
    [data-testid="stContainer"] {
        border-radius: var(--radius) !important;
        border: 1px solid var(--border) !important;
        box-shadow: var(--shadow) !important;
        background-color: var(--bg) !important;
        padding: 1.25rem 1.5rem !important;
    }

    [data-testid="stVerticalBlock"] [data-testid="stContainer"]:hover {
        box-shadow: var(--shadow-hover) !important;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background-color: var(--bg-soft);
        border: 1px solid var(--border);
        border-radius: var(--radius-sm);
        padding: 0.6rem 0.9rem;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
        font-size: 0.8rem !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--text) !important;
        font-weight: 700 !important;
    }

    /* Inputs */
    .stSelectbox > div, .stTextArea > div, .stSlider {
        background-color: var(--bg) !important;
    }

    .stTextInput input, .stTextArea textarea, .stSelectbox > div > div {
        border-radius: var(--radius-sm) !important;
        border: 1px solid var(--border) !important;
    }

    .stSlider [data-testid="stThumbValue"] {
        color: var(--brand) !important;
    }

    /* Primary button */
    .stButton > button[data-baseweb="button"][kind="primary"],
    .stButton > button[data-testid="baseButton-primary"] {
        background-color: var(--brand) !important;
        border-color: var(--brand) !important;
        color: #ffffff !important;
        border-radius: var(--radius-sm) !important;
        font-weight: 700 !important;
        padding: 0.7rem 1.5rem !important;
        box-shadow: var(--shadow) !important;
        transition: background-color 0.15s ease, transform 0.05s ease;
    }

    .stButton > button[data-baseweb="button"][kind="primary"]:hover,
    .stButton > button[data-testid="baseButton-primary"]:hover {
        background-color: var(--brand-dark) !important;
        border-color: var(--brand-dark) !important;
    }

    .stButton > button[data-baseweb="button"][kind="primary"]:active,
    .stButton > button[data-testid="baseButton-primary"]:active {
        transform: scale(0.99);
    }

    /* Secondary / default buttons */
    .stButton > button[data-baseweb="button"]:not([kind="primary"]) {
        border-radius: var(--radius-sm) !important;
        border: 1px solid var(--border) !important;
    }

    /* Dividers softer */
    hr {
        border-color: var(--border) !important;
        margin-top: 1.5rem !important;
        margin-bottom: 1.5rem !important;
    }

    /* Captions / info */
    .stCaption {
        color: var(--muted) !important;
    }

    .stInfo {
        border-radius: var(--radius-sm) !important;
        border-left: 4px solid var(--brand) !important;
    }

    .stAlert {
        border-radius: var(--radius-sm) !important;
    }

    [data-testid="stForm"] {
        background-color: var(--bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.5rem 1.75rem;
        box-shadow: var(--shadow);
    }

    a {
        color: var(--brand) !important;
    }

    /* Hero */
    .hero { text-align: center; margin-bottom: 2rem; }
    .hero h1 { font-size: 1.85rem; font-weight: 800; letter-spacing: -0.02em; color: var(--text); margin-bottom: 0.3rem; }
    .hero p { font-size: 0.95rem; color: var(--muted); margin: 0; }

    /* Steps */
    .steps { display: flex; gap: 1rem; margin-bottom: 2rem; }
    .step {
        flex: 1; text-align: left;
        background: var(--bg); border: 1px solid var(--border);
        border-radius: var(--radius-sm); padding: 1.25rem; box-shadow: var(--shadow);
    }
    .step__num {
        display: inline-block; width: 30px; height: 30px; line-height: 30px; text-align: center;
        border-radius: 50%; background: var(--brand); color: #fff; font-weight: 700; font-size: 0.8rem;
        margin-bottom: 0.45rem;
    }
    .step__title { display: block; font-weight: 700; font-size: 0.92rem; color: var(--text); margin-bottom: 0.2rem; }
    .step__desc { font-size: 0.82rem; color: var(--muted); line-height: 1.45; }

    /* Footer */
    .site-footer {
        text-align: center; margin-top: 2.5rem; padding-top: 1.2rem;
        border-top: 1px solid var(--border); font-size: 0.82rem; color: var(--muted);
        letter-spacing: 0.02em;
    }

    @media (max-width: 640px) {
        .steps { flex-direction: column; }
    }

    /* Result cards — match web UI .result-card styling */
    .result-card {
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 20px 24px;
        margin-bottom: 16px;
        background: var(--bg);
        box-shadow: var(--shadow);
        transition: box-shadow 0.15s ease, transform 0.05s ease;
    }
    .result-card:hover {
        box-shadow: var(--shadow-hover);
    }
    .result-card h3 {
        margin: 0 0 12px 0;
        font-size: 19px;
        font-weight: 700;
        color: var(--text);
    }
    .result-card p {
        margin: 6px 0;
        font-size: 14px;
        color: var(--muted);
    }
    .result-card p:first-of-type {
        color: var(--brand);
        font-weight: 600;
    }
</style>
"""

# Must be first Streamlit command
st.set_page_config(
    page_title="Zomato AI Restaurant Recommender",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(AIRBNB_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_cities():
    """Load distinct cities from dataset."""
    from src.data_loading import load_processed
    df = load_processed()
    return sorted(df["city"].dropna().unique().tolist())


@st.cache_data(show_spinner=False)
def load_price_tiers():
    """Load sensible price tiers from dataset."""
    from src.data_loading import load_processed
    df = load_processed()
    max_price = int(df["avg_cost_for_two"].max())
    base_tiers = [300, 500, 1000, 1500, 2000, 3000, 5000]
    tiers = [t for t in base_tiers if t <= max_price]
    if max_price > 5000:
        tiers.append(max_price)
    return tiers


def load_secrets():
    """Load secrets from Streamlit secrets or environment.

    Falls back to os.environ (populated by python-dotenv) when
    ``.streamlit/secrets.toml`` is absent — avoids a crash on first
    clone before secrets are configured.
    """
    try:
        secrets = st.secrets
        for key in ("GROQ_API_KEY", "GROQ_MODEL", "RESTAURANTS_PARQUET", "BOOTSTRAP_MAX_ROWS"):
            if key in secrets:
                os.environ[key] = str(secrets[key])
    except Exception:
        pass


def bootstrap_data():
    """Ensure data exists, build if missing."""
    from src.data_loading import get_data_path, main as load_data

    data_path = os.getenv("RESTAURANTS_PARQUET", get_data_path())
    if not Path(data_path).exists():
        with st.spinner("🔄 Building restaurant database (first run)..."):
            load_data()
        st.success("✅ Database ready!")


load_secrets()
bootstrap_data()

from src.web.pipeline import run_pipeline_structured
from src.user_input import UserInput


def render_card(item, rank):
    """Render a single recommendation card matching web UI styling."""
    card_html = f"""
    <div class="result-card">
        <h3>{rank}. {item.name}</h3>
        <p>Rate: {item.rate_numeric:.1f} ⭐</p>
        <p>Approx. cost for two: ₹{item.approx_cost_for_two:,}</p>
        <p>Location: {item.location}</p>
        <p>Cuisines: {item.cuisines}</p>
        <p>Rationale: {item.rationale}</p>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)


def main():
    # Hero section
    st.markdown(
        """
        <div class="hero">
            <h1>Restaurant picks, tuned to your locality and budget.</h1>
            <p>A smarter way to find where to eat next.</p>
        </div>
        <div class="steps">
            <div class="step">
                <span class="step__num">01</span>
                <span class="step__title">Share your vibe</span>
                <span class="step__desc">Set your locality, price tier, and any preferences — cuisine, diet, whatever matters.</span>
            </div>
            <div class="step">
                <span class="step__num">02</span>
                <span class="step__title">We rank it</span>
                <span class="step__desc">Restaurants get filtered and ranked, powered by LLM reasoning.</span>
            </div>
            <div class="step">
                <span class="step__num">03</span>
                <span class="step__title">Pick &amp; go</span>
                <span class="step__desc">Ranked picks with rating, cost, and a short note on why each one fits.</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Load dropdown options
    with st.spinner("Loading options..."):
        cities = load_cities()
        price_tiers = load_price_tiers()

    with st.form("recommend_form"):
        col1, col2 = st.columns(2)
        with col1:
            city = st.selectbox(
                "📍 City / Locality",
                options=cities,
                index=None,
                placeholder="Select a city/locality",
            )
        with col2:
            price = st.selectbox(
                "💰 Max Budget for Two (₹)",
                options=price_tiers,
                index=None,
                placeholder="Select max budget",
                format_func=lambda x: f"₹{x:,}" + ("+" if x > 5000 else ""),
            )

        preferences = st.text_area(
            "🎯 Preferences (optional)",
            placeholder="e.g., vegetarian friendly, quiet, North Indian, romantic",
            help="Cuisine, vibe, dietary requirements, etc.",
        )

        top_k = st.slider("🔢 No of Recommendations", 1, 20, 10)

        submitted = st.form_submit_button("🔍 Find Restaurants", type="primary", use_container_width=True)

    if submitted:
        if not city or price is None:
            st.error("Please select both city and budget.")
            return

        try:
            input_data = UserInput(
                city=city,
                price=price,
                preferences=preferences.strip() if preferences.strip() else None,
                top_k=top_k,
            )
        except Exception as e:
            st.error(f"Invalid input: {e}")
            return

        st.divider()
        st.subheader("📋 Search Summary")
        cols = st.columns(3)
        cols[0].metric("Location", input_data.city)
        cols[1].metric("Budget", f"₹{input_data.price:,}")
        cols[2].metric("Top K", input_data.top_k)
        if input_data.preferences:
            st.info(f"🎯 Preferences: {input_data.preferences}")

        with st.spinner("🤖 AI is ranking restaurants..."):
            result = run_pipeline_structured(input_data)

        if result.used_fallback:
            st.warning("⚠️ Using fallback ranking (AI service temporarily unavailable)")

        if not result.items:
            st.error("😔 No restaurants found matching your criteria.")
            st.info("Try increasing your budget or checking the location spelling.")
            return

        st.divider()
        st.subheader(f"✨ Top {len(result.items)} Recommendations")

        for i, item in enumerate(result.items, 1):
            render_card(item, i)

        st.divider()

    st.markdown(
        '<div class="site-footer">Zomato AI · Built on Groq · Ranked in real time</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()