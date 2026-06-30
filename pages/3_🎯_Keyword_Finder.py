# ============================================
# PAGE 3 — Keyword Finder
# Two modes: Browse + Live Search
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
import time
from pytrends.request import TrendReq

st.set_page_config(
    page_title = "Keyword Finder — NicheIQ",
    page_icon  = "🎯",
    layout     = "wide"
)

# ── LOAD DATA ───────────────────────────────
@st.cache_data
def load_data():
    keywords = pd.read_csv('data/keywords_clean.csv')
    master   = pd.read_csv('data/master_data.csv')
    return keywords, master

keywords, master = load_data()

# ── LIVE KEYWORD SEARCH FUNCTION ─────────────
def get_live_keywords(topic: str) -> dict:
    topic_clean = topic.strip().lower()
    queries = [
        f"{topic_clean} for beginners",
        f"how to {topic_clean}",
        f"{topic_clean} tips",
        f"best {topic_clean} guide",
        f"{topic_clean} ideas",
    ]

    try:
        pytrends = TrendReq(hl='en-US', tz=360)
        results  = []

        for query in queries:
            try:
                pytrends.build_payload(
                    [query],
                    cat=0,
                    timeframe='today 12-m',
                    geo='',
                    gprop=''
                )
                data = pytrends.interest_over_time()

                if not data.empty:
                    data   = data.drop(columns=['isPartial'], errors='ignore')
                    col    = query if query in data.columns else data.columns[0]
                    scores = data[col]
                    avg    = round(float(scores.mean()), 1)
                    maxv   = round(float(scores.max()), 1)

                    half        = len(scores) // 2
                    first_half  = scores.iloc[:half].mean()
                    second_half = scores.iloc[half:].mean()
                    change      = round(second_half - first_half, 2)

                    if change > 3:    trend = '📈 Growing'
                    elif change < -3: trend = '📉 Declining'
                    else:             trend = '➡️ Stable'

                    if avg >= 60:   difficulty = '🔴 Hard'
                    elif avg >= 30: difficulty = '🟡 Medium'
                    else:           difficulty = '🟢 Easy'

                    if avg >= 60:        vol_score = 15
                    elif avg >= 40:      vol_score = 28
                    elif avg >= 20:      vol_score = 35
                    elif avg >= 10:      vol_score = 25
                    else:                vol_score = 10

                    if difficulty == '🟢 Easy':    comp_score = 40
                    elif difficulty == '🟡 Medium': comp_score = 25
                    else:                            comp_score = 10

                    trend_bonus = 10 if trend == '📈 Growing' else 0
                    opp_score   = min(100, vol_score + comp_score + trend_bonus)

                    results.append({
                        'keyword'          : query,
                        'avg_interest'     : avg,
                        'max_interest'     : maxv,
                        'trend'            : trend,
                        'difficulty'       : difficulty,
                        'opportunity_score': opp_score,
                    })

                time.sleep(3)

            except Exception:
                continue

        if not results:
            return {'status': 'error', 'error': 'No data returned'}

        df_results  = pd.DataFrame(results).sort_values(
            'opportunity_score', ascending=False
        )
        blog_titles = [
            f"The Complete Beginner's Guide to {topic.title()}",
            f"Top 10 {topic.title()} Tips You Need to Know",
            f"How to Get Started with {topic.title()} — Step by Step",
            f"Why {topic.title()} is Easier Than You Think",
            f"Best Free Resources for {topic.title()} Beginners",
            f"{topic.title()} for Busy People — Quick Start Guide",
        ]

        return {
            'status'      : 'success',
            'topic'       : topic,
            'results'     : df_results,
            'blog_titles' : blog_titles,
            'best_keyword': df_results.iloc[0]['keyword'],
            'best_score'  : df_results.iloc[0]['opportunity_score'],
            'error'       : None,
        }

    except Exception as e:
        return {'status': 'error', 'error': str(e)}


# ── HEADER ──────────────────────────────────
st.title("🎯 Keyword Finder")
st.markdown("Find the best keywords — browse our database or search any topic live.")
st.divider()

# ── MODE SELECTOR ────────────────────────────
mode = st.radio(
    "Choose your mode:",
    options=["🔍 Search Mode", "📋 Browse Mode"],
    horizontal=True
)

st.divider()

# ════════════════════════════════════════════
# MODE 1 — SEARCH MODE
# ════════════════════════════════════════════
if mode == "🔍 Search Mode":

    st.markdown("### 🔍 Live Keyword Search")
    st.markdown("Type any blog topic and get real keyword suggestions from Google Trends.")

    col1, col2 = st.columns([3, 1])

    with col1:
        topic_input = st.text_input(
            "Enter your blog topic:",
            placeholder="e.g. cooking for seniors, AI for parents, budget travel...",
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        search_btn = st.button(
            "🔍 Find Keywords",
            use_container_width=True
        )

    if search_btn and topic_input:
        with st.spinner(f'Searching live keywords for "{topic_input}"... Takes 20-30 seconds...'):
            result = get_live_keywords(topic_input)
            st.session_state['kw_result'] = result
            st.session_state['kw_topic']  = topic_input

    if not topic_input and not search_btn:
        st.info("👆 Type a topic above and click Find Keywords to get started!")

    # Show results
    if 'kw_result' in st.session_state:
        result = st.session_state['kw_result']
        topic  = st.session_state.get('kw_topic', '')

        if result['status'] == 'success':
            df = result['results']

            st.markdown(f"### 📊 Results for: **{topic}**")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Keywords Found",  len(df))
            with col2:
                st.metric("Best Score",      f"{result['best_score']}/100")
            with col3:
                easy = len(df[df['difficulty'] == '🟢 Easy'])
                st.metric("Easy Keywords",   f"{easy} found")
            with col4:
                st.metric("Best Keyword",    result['best_keyword'])

            st.divider()

            st.markdown("#### 📋 Keyword Scores")
            for _, row in df.iterrows():
                col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
                with col1:
                    st.markdown(f"**{row['keyword']}**")
                with col2:
                    st.markdown(f"Interest: **{row['avg_interest']}/100**")
                with col3:
                    st.markdown(f"{row['difficulty']}")
                with col4:
                    st.markdown(f"{row['trend']}")
                with col5:
                    st.markdown(f"Score: **{row['opportunity_score']}/100**")

            st.divider()

            st.markdown("#### 📈 Opportunity Chart")
            fig = px.bar(
                df.sort_values('opportunity_score'),
                x='opportunity_score',
                y='keyword',
                orientation='h',
                color='difficulty',
                color_discrete_map={
                    '🟢 Easy'  : '#4CAF50',
                    '🟡 Medium': '#FF9800',
                    '🔴 Hard'  : '#F44336',
                },
                title=f'Keyword Opportunities for "{topic}"',
            )
            fig.update_layout(
                height        = 350,
                plot_bgcolor  = '#f8f9fa',
                paper_bgcolor = 'white',
            )
            st.plotly_chart(fig, use_container_width=True)

            st.divider()

            st.markdown("#### 💡 Blog Post Title Suggestions")
            for title in result['blog_titles']:
                st.markdown(f"- {title}")

            st.divider()

            csv = df.to_csv(index=False)
            st.download_button(
                label     = "⬇️ Download Keywords as CSV",
                data      = csv,
                file_name = f"keywords_{topic.replace(' ','_')}.csv",
                mime      = "text/csv"
            )

            if st.button("🗑️ Clear Results"):
                del st.session_state['kw_result']
                del st.session_state['kw_topic']
                st.rerun()

        else:
            st.error(f"Could not find keywords. Error: {result['error']}")

# ════════════════════════════════════════════
# MODE 2 — BROWSE MODE
# ════════════════════════════════════════════
else:

    st.markdown("### 📋 Browse All 60 Pre-Researched Keywords")

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        all_niches      = sorted(keywords['niche'].unique().tolist())
        selected_niches = st.multiselect(
            "Filter by Niche:",
            options=all_niches,
            default=all_niches,
        )

    with col2:
        all_audiences      = sorted(keywords['audience'].unique().tolist())
        selected_audiences = st.multiselect(
            "Filter by Audience:",
            options=all_audiences,
            default=all_audiences,
        )

    with col3:
        selected_difficulty = st.multiselect(
            "Filter by Difficulty:",
            options=['🟢 Easy', '🟡 Medium', '🔴 Hard'],
            default=['🟢 Easy', '🟡 Medium', '🔴 Hard'],
        )

    col1, col2 = st.columns(2)
    with col1:
        min_searches = st.slider(
            "Minimum Monthly Searches:",
            min_value=0,
            max_value=110000,
            value=0,
            step=1000,
        )
    with col2:
        min_opportunity = st.slider(
            "Minimum Opportunity Score:",
            min_value=0,
            max_value=100,
            value=0,
            step=5,
        )

    # Apply filters
    filtered_kw = keywords.copy()

    if selected_niches:
        filtered_kw = filtered_kw[filtered_kw['niche'].isin(selected_niches)]
    if selected_audiences:
        filtered_kw = filtered_kw[filtered_kw['audience'].isin(selected_audiences)]
    if selected_difficulty:
        filtered_kw = filtered_kw[filtered_kw['difficulty_label'].isin(selected_difficulty)]

    filtered_kw = filtered_kw[
        (filtered_kw['monthly_searches'] >= min_searches) &
        (filtered_kw['opportunity_score'] >= min_opportunity)
    ].sort_values('opportunity_score', ascending=False)

    st.divider()

    # Summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Keywords Found",  len(filtered_kw))
    with col2:
        easy_count = len(filtered_kw[filtered_kw['difficulty_label'] == '🟢 Easy'])
        st.metric("Easy Keywords",   easy_count)
    with col3:
        if len(filtered_kw) > 0:
            st.metric("Avg Monthly Searches",
                      f"{int(filtered_kw['monthly_searches'].mean()):,}")
        else:
            st.metric("Avg Monthly Searches", "0")
    with col4:
        if len(filtered_kw) > 0:
            st.metric("Avg Opportunity Score",
                      f"{filtered_kw['opportunity_score'].mean():.1f}/100")
        else:
            st.metric("Avg Opportunity Score", "0")

    st.divider()

    if len(filtered_kw) == 0:
        st.warning("No keywords match your filters. Try adjusting the filters above.")

    else:
        # Keyword table
        st.markdown("### 📋 Keyword Results")

        display_df = filtered_kw[[
            'keyword', 'niche', 'audience',
            'monthly_searches', 'difficulty_label',
            'opportunity_score'
        ]].copy()

        display_df.columns = [
            'Keyword', 'Niche', 'Audience',
            'Monthly Searches', 'Difficulty',
            'Opportunity Score'
        ]

        display_df['Monthly Searches'] = display_df['Monthly Searches'].apply(
            lambda x: f"{x:,}"
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            height=400,
            hide_index=True
        )

        st.divider()

        # Opportunity matrix
        st.markdown("### 🔵 Keyword Opportunity Matrix")

        fig = px.scatter(
            filtered_kw,
            x='seo_difficulty',
            y='monthly_searches',
            size='opportunity_score',
            color='niche',
            hover_name='keyword',
            hover_data={
                'monthly_searches' : ':,',
                'seo_difficulty'   : True,
                'opportunity_score': True,
                'audience'         : True,
            },
            labels={
                'seo_difficulty'  : 'SEO Difficulty (lower = easier)',
                'monthly_searches': 'Monthly Searches',
            },
            title='Keyword Opportunity Matrix — Find Your Sweet Spot',
            size_max=40,
        )

        fig.update_layout(
            height        = 550,
            plot_bgcolor  = '#f8f9fa',
            paper_bgcolor = 'white',
        )

        fig.add_vrect(
            x0=0, x1=45,
            fillcolor='green',
            opacity=0.05,
            annotation_text='🎯 Sweet Spot',
            annotation_position='top left'
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # Top 3 per niche
        st.markdown("### 🏆 Top 3 Keywords Per Niche")

        for niche in sorted(filtered_kw['niche'].unique()):
            niche_kw = filtered_kw[filtered_kw['niche'] == niche].head(3)
            if len(niche_kw) == 0:
                continue

            with st.expander(f"📂 {niche}"):
                cols = st.columns(min(len(niche_kw), 3))
                for i, (_, row) in enumerate(niche_kw.iterrows()):
                    with cols[i]:
                        st.markdown(f"**{row['keyword']}**")
                        st.metric("Searches/Month", f"{row['monthly_searches']:,}")
                        st.metric("Difficulty",     row['difficulty_label'])
                        st.metric("Opportunity",    f"{row['opportunity_score']}/100")
                        st.markdown(f"*{row['audience']}*")

        st.divider()

        # Download
        csv = filtered_kw.to_csv(index=False)
        st.download_button(
            label     = "⬇️ Download Filtered Keywords as CSV",
            data      = csv,
            file_name = "nicheiq_keywords.csv",
            mime      = "text/csv"
        )

# ── FOOTER ───────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem; padding:20px'>
        NicheIQ — Keywords sourced from real SEO data + live Google Trends
    </div>
""", unsafe_allow_html=True)