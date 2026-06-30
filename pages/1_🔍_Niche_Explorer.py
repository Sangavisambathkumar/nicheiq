# ============================================
# PAGE 1 — Niche Explorer
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title = "Niche Explorer — NicheIQ",
    page_icon  = "🔍",
    layout     = "wide"
)

# Load data
@st.cache_data
def load_data():
    master   = pd.read_csv('data/master_data.csv')
    keywords = pd.read_csv('data/keywords_clean.csv')
    return master, keywords

master, keywords = load_data()

# ── HEADER ──────────────────────────────────
st.title("🔍 Niche Explorer")
st.markdown("Browse all 12 analysed blog niches — filter, compare and find your perfect fit.")
st.divider()

# ── FILTERS ─────────────────────────────────
st.markdown("### 🎛️ Filter Niches")

col1, col2, col3 = st.columns(3)

with col1:
    selected_badges = st.multiselect(
        "Filter by Rating",
        options=master['score_badge'].unique().tolist(),
        default=master['score_badge'].unique().tolist()
    )

with col2:
    selected_trends = st.multiselect(
        "Filter by Trend",
        options=master['trend_direction'].unique().tolist(),
        default=master['trend_direction'].unique().tolist()
    )

with col3:
    min_score = st.slider(
        "Minimum Niche Score",
        min_value=0,
        max_value=100,
        value=0
    )

# Apply filters
filtered = master[
    (master['score_badge'].isin(selected_badges)) &
    (master['trend_direction'].isin(selected_trends)) &
    (master['niche_score'] >= min_score)
].sort_values('niche_score', ascending=False)

st.markdown(f"**Showing {len(filtered)} of {len(master)} niches**")
st.divider()

# ── NICHE CARDS ─────────────────────────────
st.markdown("### 📊 Niche Results")

for _, row in filtered.iterrows():
    with st.expander(
        f"{row['niche']}  |  {row['niche_score']}/100  {row['score_badge']}  |  {row['trend_direction']}",
        expanded=False
    ):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Niche Score",      f"{row['niche_score']}/100")
        with col2:
            st.metric("Search Interest",  f"{row['avg_interest']}/100")
        with col3:
            st.metric("Audience Size",    row['audience_size_label'])
        with col4:
            st.metric("Easy Keywords",    f"{int(row['easy_keywords'])} available")

        st.markdown("**Top Keywords For This Niche:**")

        niche_kw = keywords[
            keywords['niche'] == row['niche']
        ].sort_values('opportunity_score', ascending=False)

        for _, kw in niche_kw.iterrows():
            st.markdown(
                f"- **{kw['keyword']}** — "
                f"{kw['monthly_searches']:,} searches/month | "
                f"{kw['difficulty_label']} | "
                f"Score: {kw['opportunity_score']}/100"
            )

st.divider()

# ── BAR CHART ───────────────────────────────
st.markdown("### 📈 Niche Score Comparison")

fig = px.bar(
    filtered.sort_values('niche_score'),
    x='niche_score',
    y='niche',
    orientation='h',
    color='niche_score',
    color_continuous_scale='RdYlGn',
    labels={'niche_score': 'Niche Score', 'niche': 'Niche'},
    title='Niche Viability Scores — All Filtered Niches'
)

fig.update_layout(
    height          = 500,
    coloraxis_showscale = False,
    plot_bgcolor    = '#f8f9fa',
    paper_bgcolor   = 'white',
)

fig.add_vline(x=70, line_dash="dash", line_color="green",  annotation_text="Strong")
fig.add_vline(x=55, line_dash="dash", line_color="blue",   annotation_text="Solid")
fig.add_vline(x=40, line_dash="dash", line_color="orange", annotation_text="Risky")

st.plotly_chart(fig, use_container_width=True)

# ── BUBBLE CHART ────────────────────────────
st.markdown("### 🫧 Niche Score vs Search Interest")

fig2 = px.scatter(
    filtered,
    x='niche_score',
    y='avg_interest',
    size='avg_monthly_views',
    color='niche_score',
    color_continuous_scale='RdYlGn',
    hover_name='niche',
    size_max=60,
    labels={
        'niche_score'  : 'Niche Score',
        'avg_interest' : 'Search Interest',
    },
    title='Niche Score vs Search Interest (Bubble = Audience Size)'
)

fig2.update_layout(
    height       = 500,
    plot_bgcolor = '#f8f9fa',
    paper_bgcolor= 'white',
)

st.plotly_chart(fig2, use_container_width=True)

# ── FOOTER ──────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem'>
        NicheIQ — Data from Google Trends, HackerNews & Wikipedia
    </div>
""", unsafe_allow_html=True)