# ============================================
# NICHEIQ — Home Page
# Home.py
# ============================================

import streamlit as st

# Page configuration
st.set_page_config(
    page_title            = "NicheIQ — Blog Niche Validator",
    page_icon             = "📡",
    layout                = "wide",
    initial_sidebar_state = "expanded"
)

# Custom CSS
st.markdown("""
    <style>
        [data-testid="stSidebarNav"]::before {
            content        : "NicheIQ";
            display        : block;
            font-size      : 1.3rem;
            font-weight    : 800;
            color          : #1a1a2e;
            padding        : 20px 20px 10px 20px;
            letter-spacing : 1px;
            border-bottom  : 2px solid #667eea;
            margin-bottom  : 10px;
        }
        .main-title {
            font-size   : 3rem;
            font-weight : 800;
            color       : #1a1a2e;
            text-align  : center;
            padding     : 20px 0 5px 0;
        }
        .sub-title {
            font-size      : 1.2rem;
            color          : #555;
            text-align     : center;
            padding-bottom : 30px;
        }
        .metric-card {
            background    : linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding       : 20px;
            border-radius : 12px;
            color         : white;
            text-align    : center;
        }
        .metric-value {
            font-size   : 2.5rem;
            font-weight : 800;
        }
        .metric-label {
            font-size : 0.9rem;
            opacity   : 0.9;
        }
        .feature-card {
            background    : #f8f9ff;
            border        : 1px solid #e0e7ff;
            border-radius : 12px;
            padding       : 20px;
            margin        : 10px 0;
            height        : 100%;
        }
        .stButton > button {
            background    : linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color         : white;
            border        : none;
            border-radius : 8px;
            padding       : 10px 25px;
            font-weight   : 600;
            font-size     : 1rem;
        }
    </style>
""", unsafe_allow_html=True)

# ── HEADER ──────────────────────────────────
st.markdown(
    '<div class="main-title">📡 NicheIQ</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-title">The Smart Blog Niche Validator — '
    'Find your perfect niche with real data</div>',
    unsafe_allow_html=True
)

st.divider()

# ── QUICK STATS ─────────────────────────────
st.markdown("### 📊 Project At A Glance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
        <div class="metric-card">
            <div class="metric-value">12</div>
            <div class="metric-label">Niches Analysed</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="metric-card">
            <div class="metric-value">60</div>
            <div class="metric-label">Keywords Tracked</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="metric-card">
            <div class="metric-value">7</div>
            <div class="metric-label">Audiences Compared</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
        <div class="metric-card">
            <div class="metric-value">3</div>
            <div class="metric-label">Data Sources</div>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ── HOW IT WORKS ────────────────────────────
st.markdown("### 🚀 How NicheIQ Works")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
        <div class="feature-card">
            <h3>🔍 Step 1 — Choose Your Niche</h3>
            <p>Browse 12 pre-analysed blog categories
            or type any custom niche you have in mind.
            Filter by score, trend and difficulty.</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="feature-card">
            <h3>👥 Step 2 — Select Your Audience</h3>
            <p>Pick from 7 target audiences or define
            your own. Compare multiple audiences
            side by side using real data.</p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="feature-card">
            <h3>📊 Step 3 — Get Your Analysis</h3>
            <p>Receive a data backed niche score,
            keyword recommendations and a ready
            to use 3 month content plan.</p>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ── TOP FINDINGS ────────────────────────────
st.markdown("### 🏆 Top Finding From Our Research")

col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("""
        <div class="feature-card">
            <h3>💻 Technology & AI is the #1 Niche Right Now</h3>
            <p><strong>Niche Score: 79.3/100 ⭐ Strong</strong></p>
            <p>Our data analysis across Google Trends, HackerNews
            and Wikipedia confirms that Technology & AI has:</p>
            <ul>
                <li>🔥 Massive audience size</li>
                <li>📈 Growing search interest</li>
                <li>🟢 Easy entry keywords available</li>
                <li>👥 Strong demand across all 7 audiences</li>
            </ul>
            <p><em>And the best part? Most content is written for
            experts — leaving a huge gap for beginner friendly
            blogs.</em></p>
            <hr style="border:1px solid #e0e7ff; margin:12px 0">
            <p><strong>📊 Key Data Points:</strong></p>
            <ul>
                <li>💬 ChatGPT alone gets
                <strong>43M Wikipedia views/year</strong></li>
                <li>🔍 "AI for beginners" gets
                <strong>33,000 searches/month</strong></li>
                <li>👨‍👩‍👧 Parents & Business Owners are the
                <strong>top 2 audiences</strong></li>
                <li>✅ <strong>2 easy keywords</strong> available
                for new bloggers to rank</li>
                <li>📈 Interest has been
                <strong>growing consistently</strong> since 2023</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("#### 🏆 Top 3 Niches For New Bloggers")
    st.markdown("*Based on our full data analysis:*")
    st.markdown("<br>", unsafe_allow_html=True)

    st.success("""
    🥇 **Technology & AI** — 79.3/100 ⭐ Strong
    - Best for: Parents & Business Owners
    - Top keyword: "ChatGPT for parents" 🟢 Easy
    """)

    st.info("""
    🥈 **Health & Wellness** — 64.4/100 🟢 Solid
    - Best for: Parents & Senior Citizens
    - Top keyword: "wellness tips for busy moms" 🟢 Easy
    """)

    st.warning("""
    🥉 **Food & Cooking** — 58.6/100 🟢 Solid
    - Best for: Parents & Students
    - Top keyword: "easy recipes for busy parents" 🟢 Easy
    """)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
        <div class="feature-card">
            <p>💡 <strong>Pro Tip:</strong> Start with
            Technology & AI targeting Parents — it has
            the highest score and lowest competition
            combination in our entire dataset.</p>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ── NAVIGATION GUIDE ────────────────────────
st.markdown("### 🗺️ Explore The Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
        <div class="feature-card">
            <h3>🔍 Niche Explorer</h3>
            <p>Browse all 12 analysed niches
            with scores, trends and keywords.
            Filter by rating and difficulty.</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="feature-card">
            <h3>👥 Audience Analyser</h3>
            <p>Compare up to 4 audiences side
            by side. Includes live custom
            audience scoring.</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="feature-card">
            <h3>🎯 Keyword Finder</h3>
            <p>Search any topic for live keyword
            suggestions or browse all 60
            pre-researched keywords.</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="feature-card">
            <h3>📝 Blog Planner</h3>
            <p>Type any topic and get a full
            3 month content calendar with
            blog titles and PDF download.</p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="feature-card">
            <h3>📥 Download Report</h3>
            <p>Export your complete analysis
            as a professional PDF report
            with your name and blog name.</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="feature-card">
            <h3>🔎 Custom Niche Scorer</h3>
            <p>Type any niche and get an instant
            live scored analysis with radar
            chart and blog post ideas.</p>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ── DATA SOURCES ────────────────────────────
st.markdown("### 🔬 Our Data Sources")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
        <div class="feature-card">
            <h3>📈 Google Trends</h3>
            <p>12 months of real search interest
            data for every niche. Shows whether
            interest is growing, stable or
            declining over time.</p>
            <p><strong>Data points:</strong> 636 weekly readings</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <div class="feature-card">
            <h3>💬 HackerNews</h3>
            <p>Community engagement scores from
            real discussions. Shows how actively
            people talk about each niche online.</p>
            <p><strong>Data points:</strong> 697 posts analysed</p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <div class="feature-card">
            <h3>📖 Wikipedia</h3>
            <p>Annual page view counts for each
            niche topic. Used as a proxy for
            total audience size worldwide.</p>
            <p><strong>Data points:</strong> 36 articles tracked</p>
        </div>
    """, unsafe_allow_html=True)

st.divider()

# ── FOOTER ───────────────────────────────────
st.markdown("""
    <div style='text-align:center; color:#999;
    font-size:0.85rem; padding:20px'>
        NicheIQ — Built with Python, Streamlit,
        Google Trends, HackerNews & Wikipedia
        <br>Data collected and analysed using
        real APIs — not assumptions
    </div>
""", unsafe_allow_html=True)