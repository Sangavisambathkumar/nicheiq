# ============================================
# PAGE 2 — Audience Analyser
# Complete version with Live Custom Audience
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.live_search import get_live_trend_score

st.set_page_config(
    page_title = "Audience Analyser — NicheIQ",
    page_icon  = "👥",
    layout     = "wide"
)

# ── LOAD DATA ───────────────────────────────
@st.cache_data
def load_data():
    master    = pd.read_csv('data/master_data.csv')
    keywords  = pd.read_csv('data/keywords_clean.csv')
    audiences = pd.read_csv('data/audience_analysis.csv')
    return master, keywords, audiences

master, keywords, audiences = load_data()

# ── CONSTANTS ───────────────────────────────
AUDIENCE_NICHE_MAP = {
    'Parents & Families'     : ['Parenting & Family', 'Food & Cooking',
                                'Health & Wellness', 'Education & Learning',
                                'Environment & Sustainability'],
    'Small Business Owners'  : ['Business & Entrepreneurship', 'Technology & AI',
                                'Finance & Money'],
    'Students & Learners'    : ['Education & Learning', 'Finance & Money',
                                'Mental Health & Self Care', 'Fitness & Sports'],
    'Senior Citizens'        : ['Health & Wellness', 'Technology & AI',
                                'Travel & Lifestyle', 'Food & Cooking'],
    'Freelancers & Creators' : ['Business & Entrepreneurship', 'Fashion & Beauty',
                                'Travel & Lifestyle', 'Mental Health & Self Care'],
    'Teachers & Educators'   : ['Education & Learning', 'Technology & AI',
                                'Mental Health & Self Care'],
    'Healthcare Workers'     : ['Health & Wellness', 'Mental Health & Self Care',
                                'Technology & AI'],
}

AUDIENCE_EMOJIS = {
    'Parents & Families'     : '👨‍👩‍👧',
    'Small Business Owners'  : '🏢',
    'Students & Learners'    : '🎓',
    'Senior Citizens'        : '👴',
    'Freelancers & Creators' : '🎨',
    'Teachers & Educators'   : '📚',
    'Healthcare Workers'     : '🏥',
}

# ── HEADER ──────────────────────────────────
st.title("👥 Audience Analyser")
st.markdown("Compare target audiences side by side and find your perfect match.")
st.divider()

# ── AUDIENCE SELECTION ──────────────────────
st.markdown("### 🎯 Select Audiences To Compare")

col1, col2 = st.columns([3, 1])

with col1:
    selected_audiences = st.multiselect(
        "Choose up to 4 audiences to compare:",
        options=list(AUDIENCE_NICHE_MAP.keys()),
        default=['Parents & Families', 'Small Business Owners'],
        max_selections=4
    )

with col2:
    st.info("💡 Select up to 4 audiences from the list or analyse a custom audience below.")

if not selected_audiences:
    st.warning("Please select at least one audience to analyse.")
    st.stop()

st.divider()

# ── CUSTOM AUDIENCE ──────────────────────────
st.markdown("### ➕ Analyse a Custom Audience")
st.markdown("Type any audience not in the list above and get a **live scored analysis** using real Google Trends data.")

col1, col2 = st.columns([3, 1])

with col1:
    custom_audience = st.text_input(
        "Type your custom audience:",
        placeholder="e.g. dog owners, nurses, gamers, retired teachers...",
        help="We will search Google Trends live and score this audience for you!"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    analyse_btn = st.button(
        "🔍 Analyse Now",
        disabled=not bool(custom_audience),
        use_container_width=True
    )

if analyse_btn and custom_audience:
    with st.spinner(f'🔍 Analysing "{custom_audience}" using live Google Trends... This takes 15-20 seconds...'):
        result = get_live_trend_score(custom_audience)
        st.session_state['custom_result'] = result
        st.session_state['custom_name']   = custom_audience

# ── CUSTOM AUDIENCE RESULT ───────────────────
if 'custom_result' in st.session_state:
    result = st.session_state['custom_result']
    name   = st.session_state.get('custom_name', 'Custom Audience')

    st.markdown(f"#### 📊 Live Analysis Result for: **{name}**")

    if result['status'] == 'success':

        # Score metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Opportunity Score", f"{result['opportunity_score']}/100")
        with col2:
            st.metric("Search Interest",   f"{result['avg_interest']}/100")
        with col3:
            st.metric("Trend Direction",   result['trend_direction'])
        with col4:
            st.metric("Rating",            result['score_badge'])

        # Keywords and blog ideas
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**📝 Suggested Keywords To Target:**")
            for kw in result['suggested_keywords']:
                st.markdown(f"- `{kw}`")

        with col2:
            st.markdown("**💡 Blog Post Ideas:**")
            for idea in result['blog_ideas']:
                st.markdown(f"- {idea}")

        # Verdict
        score = result['opportunity_score']
        if score >= 70:
            st.success(f"✅ **{name}** is a strong audience! Score: {score}/100 {result['score_badge']} — Go for it!")
        elif score >= 55:
            st.info(f"🟡 **{name}** is a solid audience. Score: {score}/100 {result['score_badge']} — Worth pursuing.")
        elif score >= 40:
            st.warning(f"⚠️ **{name}** is risky. Score: {score}/100 {result['score_badge']} — Research more first.")
        else:
            st.error(f"❌ **{name}** scores low. Score: {score}/100 {result['score_badge']} — Consider a different audience.")

    else:
        st.error(f"Could not analyse this audience. Error: {result['error']}")
        st.info("Try a different audience name or check your internet connection.")

    if st.button("🗑️ Clear Custom Analysis"):
        del st.session_state['custom_result']
        del st.session_state['custom_name']
        st.rerun()

st.divider()

# ── AUDIENCE SCORECARDS ──────────────────────
st.markdown("### 📊 Audience Scorecards")

cols = st.columns(len(selected_audiences))

for i, audience in enumerate(selected_audiences):
    with cols[i]:
        row   = audiences[audiences['audience'] == audience].iloc[0]
        emoji = AUDIENCE_EMOJIS.get(audience, '👥')
        score = row['avg_niche_score']

        st.markdown(f"#### {emoji} {audience}")
        st.metric("Opportunity Score", f"{score}/100")
        st.metric("Search Interest",   f"{row['avg_interest']}/100")
        st.metric("Best Niche",        row['best_niche'])
        st.metric("Easy Keywords",     f"{int(row['easy_keywords'])} available")
        st.markdown(f"**Top Keyword:** `{row['top_keyword']}`")

st.divider()

# ── SIDE BY SIDE COMPARISON CHART ───────────
st.markdown("### 📈 Side by Side Comparison")

comparison_data = []
for audience in selected_audiences:
    row = audiences[audiences['audience'] == audience].iloc[0]
    comparison_data.append({
        'Audience'         : audience,
        'Opportunity Score': row['avg_niche_score'],
        'Search Interest'  : row['avg_interest'],
        'Easy Keywords'    : row['easy_keywords'],
    })

df_comp = pd.DataFrame(comparison_data)

fig = go.Figure()

metrics = ['Opportunity Score', 'Search Interest', 'Easy Keywords']
colors  = ['#667eea', '#f093fb', '#4facfe']

for metric, color in zip(metrics, colors):
    fig.add_trace(go.Bar(
        name         = metric,
        x            = df_comp['Audience'],
        y            = df_comp[metric],
        marker_color = color,
    ))

fig.update_layout(
    barmode       = 'group',
    title         = 'Audience Comparison — Key Metrics',
    plot_bgcolor  = '#f8f9fa',
    paper_bgcolor = 'white',
    height        = 450,
    legend        = dict(orientation='h', yanchor='bottom', y=1.02)
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── RADAR CHART ─────────────────────────────
st.markdown("### 🕸️ Audience Radar Chart")

categories   = ['Opportunity Score', 'Search Interest',
                 'Easy Keywords', 'Best Niche Score', 'Audience Size']
radar_colors = ['#667eea', '#f093fb', '#4facfe', '#43e97b']

fig2 = go.Figure()

for i, audience in enumerate(selected_audiences):
    row      = audiences[audiences['audience'] == audience].iloc[0]
    niches   = AUDIENCE_NICHE_MAP[audience]
    relevant = master[master['niche'].isin(niches)]

    avg_views_norm = min(100, round(
        relevant['avg_monthly_views'].mean() / 100000, 1
    ))

    values = [
        row['avg_niche_score'],
        row['avg_interest'],
        min(100, row['easy_keywords'] * 10),
        row['best_score'],
        avg_views_norm,
    ]

    fig2.add_trace(go.Scatterpolar(
        r         = values + [values[0]],
        theta     = categories + [categories[0]],
        fill      = 'toself',
        name      = audience,
        line_color= radar_colors[i % len(radar_colors)],
        opacity   = 0.7
    ))

fig2.update_layout(
    polar        = dict(radialaxis=dict(visible=True, range=[0, 100])),
    showlegend   = True,
    title        = 'Audience Strength Radar',
    height       = 500,
    paper_bgcolor= 'white',
)

st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── BEST NICHES PER AUDIENCE ─────────────────
st.markdown("### 🏆 Best Niches For Each Selected Audience")

for audience in selected_audiences:
    emoji    = AUDIENCE_EMOJIS.get(audience, '👥')
    niches   = AUDIENCE_NICHE_MAP[audience]
    relevant = master[master['niche'].isin(niches)].sort_values(
        'niche_score', ascending=False
    )

    st.markdown(f"#### {emoji} {audience}")

    cols = st.columns(len(relevant))
    for j, (_, niche_row) in enumerate(relevant.iterrows()):
        with cols[j]:
            st.metric(
                niche_row['niche'],
                f"{niche_row['niche_score']}/100",
                niche_row['score_badge']
            )

    audience_kw = keywords[
        keywords['niche'].isin(niches)
    ].sort_values('opportunity_score', ascending=False).head(5)

    with st.expander(f"Top 5 Keywords for {audience}"):
        for _, kw in audience_kw.iterrows():
            st.markdown(
                f"- **{kw['keyword']}** — "
                f"{kw['monthly_searches']:,}/month | "
                f"{kw['difficulty_label']} | "
                f"Score: {kw['opportunity_score']}/100"
            )

    st.divider()

# ── WINNER ───────────────────────────────────
st.markdown("### 🥇 Recommended Audience")

best       = audiences[
    audiences['audience'].isin(selected_audiences)
].sort_values('avg_niche_score', ascending=False).iloc[0]
best_emoji = AUDIENCE_EMOJIS.get(best['audience'], '👥')

st.success(f"""
**{best_emoji} {best['audience']}** is your best audience match!

- Opportunity Score : {best['avg_niche_score']}/100
- Best Niche        : {best['best_niche']}
- Top Keyword       : "{best['top_keyword']}"
- Easy Keywords     : {int(best['easy_keywords'])} quick wins available
""")

# ── FOOTER ───────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem; padding:20px'>
        NicheIQ — Audience data from Google Trends, HackerNews & Wikipedia
    </div>
""", unsafe_allow_html=True)