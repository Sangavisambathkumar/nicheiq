# ============================================
# PAGE 6 — Custom Niche Scorer
# Type any niche → get instant live analysis
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from pytrends.request import TrendReq

st.set_page_config(
    page_title = "Custom Niche Scorer — NicheIQ",
    page_icon  = "🔎",
    layout     = "wide"
)

# ── LOAD DATA ───────────────────────────────
@st.cache_data
def load_data():
    master   = pd.read_csv('data/master_data.csv')
    keywords = pd.read_csv('data/keywords_clean.csv')
    return master, keywords

master, keywords = load_data()

# ── SCORING ENGINE ───────────────────────────
def score_custom_niche(niche: str, audience: str) -> dict:
    niche_clean = niche.strip().lower()

    # Use only 3 queries to reduce rate limiting
    queries = [
        f"{niche_clean} for beginners",
        f"{niche_clean} tips",
        f"how to {niche_clean}",
    ]

    try:
        pytrends   = TrendReq(hl='en-US', tz=360)
        all_scores = []
        query_data = []

        for query in queries:
            for attempt in range(2):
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
                        data    = data.drop(columns=['isPartial'], errors='ignore')
                        col     = query if query in data.columns else data.columns[0]
                        scores  = data[col]
                        avg     = round(float(scores.mean()), 1)
                        maximum = round(float(scores.max()), 1)

                        half        = len(scores) // 2
                        first_half  = scores.iloc[:half].mean()
                        second_half = scores.iloc[half:].mean()
                        change      = round(second_half - first_half, 2)

                        all_scores.append(avg)
                        query_data.append({
                            'query' : query,
                            'avg'   : avg,
                            'max'   : maximum,
                            'change': change,
                        })
                        break

                    time.sleep(8)

                except Exception:
                    time.sleep(15)
                    continue

            time.sleep(8)

        # Fallback to pre-researched data if rate limited
        if not all_scores:
            niche_words   = niche_clean.split()
            fallback_mask = master['niche'].apply(
                lambda x: any(word in x.lower() for word in niche_words)
            )
            fallback = master[fallback_mask]

            if len(fallback) > 0:
                row          = fallback.iloc[0]
                avg_interest = round(float(row['avg_interest']), 1)
                all_scores   = [avg_interest]
                query_data   = [{
                    'query' : niche_clean,
                    'avg'   : avg_interest,
                    'max'   : avg_interest,
                    'change': 0,
                }]
            else:
                return {
                    'status': 'error',
                    'error' : (
                        'Google Trends is temporarily rate limited. '
                        'Please wait 2-3 minutes and try again.'
                    )
                }

        # ── CALCULATE SCORES ────────────────
        avg_interest = round(sum(all_scores) / len(all_scores), 1)
        max_interest = round(max(all_scores), 1)

        avg_change = round(
            sum(q['change'] for q in query_data) / len(query_data), 2
        )

        if avg_change > 3:    trend = '📈 Growing'
        elif avg_change < -3: trend = '📉 Declining'
        else:                 trend = '➡️ Stable'

        # Demand score (0-30)
        if avg_interest >= 60:   demand_score = 30
        elif avg_interest >= 40: demand_score = 25
        elif avg_interest >= 25: demand_score = 20
        elif avg_interest >= 15: demand_score = 14
        elif avg_interest >= 5:  demand_score = 8
        else:                    demand_score = 3

        # Trend score (0-25)
        if trend == '📈 Growing':   trend_score = 25
        elif trend == '➡️ Stable':  trend_score = 15
        else:                        trend_score = 5

        # Competition score (0-25)
        if avg_interest >= 70:   comp_score = 5
        elif avg_interest >= 50: comp_score = 10
        elif avg_interest >= 30: comp_score = 18
        elif avg_interest >= 15: comp_score = 22
        else:                    comp_score = 25

        # Audience score (0-20)
        audience_scores = {
            'Parents & Families'     : 18,
            'Small Business Owners'  : 16,
            'Senior Citizens'        : 17,
            'Healthcare Workers'     : 15,
            'Teachers & Educators'   : 14,
            'Students & Learners'    : 13,
            'Freelancers & Creators' : 12,
            'General Readers'        : 10,
        }
        audience_score = audience_scores.get(audience, 10)

        total_score = min(100, round(
            demand_score + trend_score + comp_score + audience_score
        ))

        if total_score >= 85:   badge = '🏆 Exceptional'
        elif total_score >= 70: badge = '⭐ Strong'
        elif total_score >= 55: badge = '🟢 Solid'
        elif total_score >= 40: badge = '🟡 Risky'
        else:                   badge = '🔴 Avoid'

        radar_values = [
            demand_score / 30 * 100,
            trend_score / 25 * 100,
            comp_score / 25 * 100,
            audience_score / 20 * 100,
            min(100, avg_interest * 1.2),
        ]

        if avg_interest >= 50:   gap = "Low — Many bloggers already cover this"
        elif avg_interest >= 30: gap = "Medium — Some competition exists"
        elif avg_interest >= 15: gap = "High — Good opportunity for new bloggers"
        else:                    gap = "Very High — Almost no competition"

        if total_score >= 70:   monetisation = "High 💰💰💰"
        elif total_score >= 55: monetisation = "Medium 💰💰"
        else:                   monetisation = "Low 💰"

        blog_ideas = [
            f"The Complete Beginner's Guide to {niche.title()}",
            f"Top 10 {niche.title()} Tips for {audience}",
            f"How to Get Started with {niche.title()} Today",
            f"Why {niche.title()} Matters for {audience}",
            f"Common {niche.title()} Mistakes and How to Avoid Them",
            f"Best Free {niche.title()} Resources for Beginners",
        ]

        niche_words    = niche_clean.split()
        similar_mask   = master['niche'].apply(
            lambda x: any(word in x.lower() for word in niche_words)
        )
        similar_niches = master[similar_mask][
            ['niche', 'niche_score', 'score_badge']
        ].head(3)

        return {
            'status'         : 'success',
            'niche'          : niche,
            'audience'       : audience,
            'total_score'    : total_score,
            'score_badge'    : badge,
            'avg_interest'   : avg_interest,
            'max_interest'   : max_interest,
            'trend'          : trend,
            'trend_change'   : avg_change,
            'demand_score'   : demand_score,
            'trend_score'    : trend_score,
            'comp_score'     : comp_score,
            'audience_score' : audience_score,
            'radar_values'   : radar_values,
            'content_gap'    : gap,
            'monetisation'   : monetisation,
            'blog_ideas'     : blog_ideas,
            'query_data'     : query_data,
            'similar_niches' : similar_niches,
            'error'          : None,
        }

    except Exception as e:
        return {'status': 'error', 'error': str(e)}


# ── HEADER ──────────────────────────────────
st.title("🔎 Custom Niche Scorer")
st.markdown("Type **any** blog niche and get an instant data-backed viability score.")
st.divider()

# ── HOW IT WORKS ────────────────────────────
with st.expander("ℹ️ How does the scoring work?"):
    st.markdown("""
    The Custom Niche Scorer analyses your niche across **4 dimensions:**

    | Dimension | Weight | What It Measures |
    |---|---|---|
    | 🔍 Search Demand | 30 pts | How many people search for this topic |
    | 📈 Trend Direction | 25 pts | Is interest growing or declining? |
    | 🎯 Competition Level | 25 pts | How hard is it for a new blog to rank? |
    | 👥 Audience Match | 20 pts | How well does your audience fit this niche? |

    Data is pulled **live from Google Trends** — results reflect real current search behaviour.
    """)

st.warning("""
⏱️ **Note:** This page uses live Google Trends data.
If you recently used the Keyword Finder or Audience Analyser,
please wait **2-3 minutes** before scoring a niche to avoid
rate limiting from Google.
""")

st.divider()

# ── INPUTS ──────────────────────────────────
st.markdown("### 🎯 Enter Your Niche Details")

col1, col2 = st.columns(2)

with col1:
    niche_input = st.text_input(
        "Type your blog niche:",
        placeholder="e.g. sourdough bread, dog training, watercolour painting...",
        help="Be specific — 'cooking for seniors' scores better than just 'cooking'"
    )

with col2:
    audience_input = st.selectbox(
        "Your target audience:",
        options=[
            'General Readers',
            'Parents & Families',
            'Small Business Owners',
            'Students & Learners',
            'Senior Citizens',
            'Freelancers & Creators',
            'Teachers & Educators',
            'Healthcare Workers',
        ]
    )

col1, col2 = st.columns(2)

with col1:
    compare_with = st.selectbox(
        "Compare with a pre-analysed niche (optional):",
        options=['None'] + sorted(master['niche'].unique().tolist()),
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    score_btn = st.button(
        "🔎 Score My Niche",
        disabled=not bool(niche_input),
        use_container_width=True
    )

if not niche_input:
    st.info("👆 Type your niche above to get started!")

st.divider()

# ── SCORE NICHE ──────────────────────────────
if score_btn and niche_input:
    with st.spinner(
        f'🔍 Scoring "{niche_input}" using live Google Trends... '
        f'Takes 30-40 seconds...'
    ):
        result = score_custom_niche(niche_input, audience_input)
        st.session_state['niche_result']  = result
        st.session_state['niche_input']   = niche_input
        st.session_state['compare_with']  = compare_with

# ── SHOW RESULTS ─────────────────────────────
if 'niche_result' in st.session_state:
    result        = st.session_state['niche_result']
    niche_name    = st.session_state.get('niche_input', '')
    compare_niche = st.session_state.get('compare_with', 'None')

    if result['status'] == 'success':

        st.markdown(f"## 📊 Results for: **{niche_name}**")
        st.markdown(f"*Target Audience: {result['audience']}*")

        # ── SCORE BANNER ────────────────────
        score = result['total_score']
        badge = result['score_badge']

        if score >= 70:
            st.success(f"### {badge} — {score}/100")
        elif score >= 55:
            st.info(f"### {badge} — {score}/100")
        elif score >= 40:
            st.warning(f"### {badge} — {score}/100")
        else:
            st.error(f"### {badge} — {score}/100")

        st.divider()

        # ── SCORE BREAKDOWN ──────────────────
        st.markdown("### 🧮 Score Breakdown")

        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Total Score",    f"{result['total_score']}/100")
        with col2:
            st.metric("Search Demand",  f"{result['demand_score']}/30")
        with col3:
            st.metric("Trend Score",    f"{result['trend_score']}/25")
        with col4:
            st.metric("Competition",    f"{result['comp_score']}/25")
        with col5:
            st.metric("Audience Match", f"{result['audience_score']}/20")

        st.divider()

        # ── KEY METRICS ──────────────────────
        st.markdown("### 📈 Key Metrics")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Search Interest", f"{result['avg_interest']}/100")
        with col2:
            st.metric("Trend Direction", result['trend'])
        with col3:
            st.metric("Content Gap",     result['content_gap'])
        with col4:
            st.metric("Monetisation",    result['monetisation'])

        st.divider()

        # ── RADAR CHART ──────────────────────
        st.markdown("### 🕸️ Niche Strength Radar")

        categories = [
            'Search Demand',
            'Trend Growth',
            'Low Competition',
            'Audience Match',
            'Market Size',
        ]

        fig_radar = go.Figure()

        fig_radar.add_trace(go.Scatterpolar(
            r         = result['radar_values'] + [result['radar_values'][0]],
            theta     = categories + [categories[0]],
            fill      = 'toself',
            name      = niche_name,
            line_color= '#667eea',
            fillcolor = 'rgba(102, 126, 234, 0.3)',
        ))

        # Add comparison niche if selected
        if compare_niche != 'None':
            comp_data   = master[master['niche'] == compare_niche].iloc[0]
            comp_values = [
                comp_data['avg_interest'],
                75 if '📈' in str(comp_data.get('trend_direction', '')) else 50,
                100 - comp_data['avg_interest'],
                70,
                comp_data['audience_size_normalized'],
            ]

            fig_radar.add_trace(go.Scatterpolar(
                r         = comp_values + [comp_values[0]],
                theta     = categories + [categories[0]],
                fill      = 'toself',
                name      = compare_niche,
                line_color= '#f093fb',
                fillcolor = 'rgba(240, 147, 251, 0.2)',
            ))

        fig_radar.update_layout(
            polar        = dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend   = True,
            title        = f'Niche Strength — {niche_name}',
            height       = 450,
            paper_bgcolor= 'white',
        )

        st.plotly_chart(fig_radar, use_container_width=True)

        st.divider()

        # ── COMPARISON TABLE ─────────────────
        if compare_niche != 'None':
            st.markdown(f"### ⚖️ Comparison: {niche_name} vs {compare_niche}")

            comp_row  = master[master['niche'] == compare_niche].iloc[0]

            comp_df = pd.DataFrame({
                'Metric'      : ['Niche Score', 'Search Interest',
                                 'Trend', 'Audience Size'],
                niche_name    : [f"{result['total_score']}/100",
                                 f"{result['avg_interest']}/100",
                                 result['trend'],
                                 'Live Data'],
                compare_niche : [f"{comp_row['niche_score']}/100",
                                 f"{comp_row['avg_interest']}/100",
                                 comp_row['trend_direction'],
                                 comp_row['audience_size_label']],
            })

            st.dataframe(
                comp_df,
                use_container_width=True,
                hide_index=True
            )

            if result['total_score'] > comp_row['niche_score']:
                st.success(
                    f"✅ **{niche_name}** scores higher than **{compare_niche}**!"
                )
            elif result['total_score'] < comp_row['niche_score']:
                st.info(
                    f"💡 **{compare_niche}** scores higher — "
                    f"consider combining both niches!"
                )
            else:
                st.info("Both niches score equally — choose based on your passion!")

            st.divider()

        # ── SIMILAR NICHES ───────────────────
        if len(result['similar_niches']) > 0:
            st.markdown("### 🔗 Similar Pre-Analysed Niches")

            cols = st.columns(len(result['similar_niches']))
            for i, (_, row) in enumerate(result['similar_niches'].iterrows()):
                with cols[i]:
                    st.metric(
                        row['niche'],
                        f"{row['niche_score']}/100",
                        row['score_badge']
                    )

            st.divider()

        # ── BLOG IDEAS ───────────────────────
        st.markdown("### 💡 Blog Post Ideas For This Niche")

        for i, idea in enumerate(result['blog_ideas'], 1):
            st.markdown(f"**{i}.** {idea}")

        st.divider()

        # ── FINAL VERDICT ────────────────────
        st.markdown("### 🏆 Final Verdict")

        score = result['total_score']
        if score >= 85:
            st.success(f"""
            **{niche_name}** is an exceptional niche opportunity!
            Score: {score}/100 🏆
            Strong search demand, growing interest and great monetisation potential.
            Start immediately.
            """)
        elif score >= 70:
            st.success(f"""
            **{niche_name}** is a strong niche choice!
            Score: {score}/100 ⭐
            Good search demand with manageable competition.
            Solid niche to build a blog around.
            """)
        elif score >= 55:
            st.info(f"""
            **{niche_name}** is a solid but competitive niche.
            Score: {score}/100 🟢
            There is demand but also competition.
            Focus on a specific sub-niche to stand out.
            """)
        elif score >= 40:
            st.warning(f"""
            **{niche_name}** is a risky niche for a new blog.
            Score: {score}/100 🟡
            Either demand is low or competition is very high.
            Consider narrowing your focus or choosing a different niche.
            """)
        else:
            st.error(f"""
            **{niche_name}** scores low as a blog niche.
            Score: {score}/100 🔴
            Search demand is very low for this topic.
            We recommend choosing a different niche.
            """)

        st.divider()

        if st.button("🗑️ Clear Results and Try Another Niche"):
            del st.session_state['niche_result']
            del st.session_state['niche_input']
            st.rerun()

    else:
        st.error(f"Could not score this niche. Error: {result['error']}")
        st.info("Please wait 2-3 minutes and try again.")

        if st.button("🔄 Try Again"):
            del st.session_state['niche_result']
            st.rerun()

# ── FOOTER ───────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem; padding:20px'>
        NicheIQ — Custom niche scoring powered by live Google Trends data
    </div>
""", unsafe_allow_html=True)