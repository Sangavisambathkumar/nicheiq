# ============================================
# PAGE 4 — Blog Planner
# Free topic input → Custom blog plan + PDF
# ============================================

import streamlit as st
import pandas as pd
import plotly.express as px
import random
import itertools
from io import BytesIO
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER

st.set_page_config(
    page_title = "Blog Planner — NicheIQ",
    page_icon  = "📝",
    layout     = "wide"
)

# ── LOAD DATA ───────────────────────────────
@st.cache_data
def load_data():
    keywords = pd.read_csv('data/keywords_clean.csv')
    master   = pd.read_csv('data/master_data.csv')
    return keywords, master

keywords, master = load_data()

# ── PDF GENERATOR ────────────────────────────
def generate_plan_pdf(df_plan, topic, audience, posts_per_month):
    buffer = BytesIO()
    doc    = SimpleDocTemplate(
        buffer,
        pagesize     = A4,
        rightMargin  = 0.75 * inch,
        leftMargin   = 0.75 * inch,
        topMargin    = 0.75 * inch,
        bottomMargin = 0.75 * inch,
    )

    styles = getSampleStyleSheet()
    today  = datetime.now().strftime("%B %d, %Y")

    title_style = ParagraphStyle(
        'Title',
        parent    = styles['Title'],
        fontSize  = 24,
        textColor = colors.HexColor('#1a1a2e'),
        spaceAfter= 6,
        alignment = TA_CENTER,
    )
    sub_style = ParagraphStyle(
        'Sub',
        parent    = styles['Normal'],
        fontSize  = 11,
        textColor = colors.HexColor('#555555'),
        spaceAfter= 4,
        alignment = TA_CENTER,
    )
    h1_style = ParagraphStyle(
        'H1',
        parent     = styles['Heading1'],
        fontSize   = 14,
        textColor  = colors.HexColor('#1a1a2e'),
        spaceAfter = 8,
        spaceBefore= 14,
    )

    table_style = TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR',     (0,0), (-1,0),  colors.white),
        ('FONTNAME',      (0,0), (-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,0),  9),
        ('BOTTOMPADDING', (0,0), (-1,0),  8),
        ('TOPPADDING',    (0,0), (-1,0),  8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1),
         [colors.white, colors.HexColor('#f0f4ff')]),
        ('FONTNAME',      (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE',      (0,1), (-1,-1), 8),
        ('TOPPADDING',    (0,1), (-1,-1), 5),
        ('BOTTOMPADDING', (0,1), (-1,-1), 5),
        ('GRID',          (0,0), (-1,-1),
         0.5, colors.HexColor('#dddddd')),
        ('ALIGN',         (0,0), (-1,-1), 'LEFT'),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ])

    content = []

    # Cover
    content.append(Spacer(1, 0.5 * inch))
    content.append(Paragraph("NicheIQ — Blog Content Plan", title_style))
    content.append(Paragraph(f"Topic: {topic}",            sub_style))
    content.append(Paragraph(f"Audience: {audience}",      sub_style))
    content.append(Paragraph(f"Generated: {today}",        sub_style))
    content.append(Spacer(1, 0.2 * inch))
    content.append(HRFlowable(
        width="100%", thickness=2,
        color=colors.HexColor('#667eea')
    ))
    content.append(Spacer(1, 0.2 * inch))

    # Summary table
    content.append(Paragraph("Plan Summary", h1_style))
    summary_data = [
        ['Metric',           'Value'],
        ['Blog Topic',       topic],
        ['Target Audience',  audience],
        ['Total Posts',      str(len(df_plan))],
        ['Posts Per Month',  str(posts_per_month)],
        ['Duration',         '3 Months'],
        ['Avg Opportunity',  f"{df_plan['opportunity'].mean():.1f}/100"],
    ]
    summary_table = Table(summary_data, colWidths=[2.5*inch, 4*inch])
    summary_table.setStyle(table_style)
    content.append(summary_table)
    content.append(Spacer(1, 0.3 * inch))

    # Month by month
    for month_num in range(1, 4):
        month_label = f'Month {month_num}'
        month_posts = df_plan[df_plan['month'] == month_label]

        if len(month_posts) == 0:
            continue

        content.append(Paragraph(f"Month {month_num}", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        plan_data = [[
            'Week', 'Blog Post Title',
            'Keyword', 'Searches/Mo',
            'Difficulty', 'Score'
        ]]

        for _, post in month_posts.iterrows():
            title_text = (
                post['title'][:40] + '...'
                if len(post['title']) > 40
                else post['title']
            )
            plan_data.append([
                post['week'],
                title_text,
                post['keyword'],
                f"{post['monthly_searches']:,}",
                post['difficulty'],
                f"{post['opportunity']}/100",
            ])

        plan_table = Table(
            plan_data,
            colWidths=[
                0.5*inch, 2.2*inch, 1.3*inch,
                0.8*inch, 0.8*inch, 0.6*inch
            ]
        )
        plan_table.setStyle(table_style)
        content.append(plan_table)
        content.append(Spacer(1, 0.2 * inch))

    # Footer
    content.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#dddddd')
    ))
    content.append(Spacer(1, 0.1 * inch))
    content.append(Paragraph(
        f"Generated by NicheIQ — The Smart Blog Niche Validator | {today}",
        sub_style
    ))

    doc.build(content)
    buffer.seek(0)
    return buffer


# ── TITLE TEMPLATES ──────────────────────────
TITLE_TEMPLATES = {
    'Beginner Guide' : [
        "The Complete Beginner's Guide to {topic}",
        "Everything You Need to Know About {topic}",
        "{topic} — A Simple Guide for Absolute Beginners",
        "What is {topic}? A Plain English Explanation",
        "Getting Started with {topic} — What Nobody Tells You",
    ],
    'How To'         : [
        "How to Use {topic} to Save Time Every Day",
        "How {topic} Can Make Your Life Easier",
        "How to Get Started with {topic} Today",
        "How to Master {topic} as a Complete Beginner",
        "How to Use {topic} Without Any Technical Knowledge",
    ],
    'Listicle'       : [
        "10 {topic} Tips That Will Change Everything",
        "5 Ways {topic} Can Help You Right Now",
        "7 Things Nobody Tells You About {topic}",
        "Top {topic} Tools Every Beginner Needs in 2026",
        "6 Reasons Why {topic} is Easier Than You Think",
    ],
    'Problem Solver' : [
        "Struggling with {topic}? Here is What to Do",
        "The Biggest {topic} Mistakes and How to Avoid Them",
        "Why {topic} Feels Hard — And How to Fix It",
        "Common {topic} Questions Answered Simply",
        "Is {topic} Right For You? An Honest Answer",
    ],
    'Practical'      : [
        "Real Life Ways to Use {topic} Starting Today",
        "{topic} for Busy People — A Quick Start Guide",
        "Save Time with {topic} — Practical Tips That Work",
        "The Easiest Way to Learn {topic} From Scratch",
        "{topic} in 10 Minutes a Day — A Beginner Plan",
    ],
}

# ── AUDIENCE OPTIONS ─────────────────────────
AUDIENCES = [
    'General Readers',
    'Parents & Families',
    'Small Business Owners',
    'Students & Learners',
    'Senior Citizens',
    'Freelancers & Creators',
    'Teachers & Educators',
    'Healthcare Workers',
]

# ── HEADER ──────────────────────────────────
st.title("📝 Blog Planner")
st.markdown("Type any blog topic and get a **personalised 3 month content calendar** instantly.")
st.divider()

# ── USER INPUTS ──────────────────────────────
st.markdown("### ✏️ Tell Us About Your Blog")

col1, col2 = st.columns(2)

with col1:
    blog_topic = st.text_input(
        "What is your blog topic?",
        placeholder="e.g. AI for beginners, healthy cooking, budget travel...",
        help="Type any topic — we build a full plan around it!"
    )

with col2:
    target_audience = st.selectbox(
        "Who is your target audience?",
        options=AUDIENCES,
        index=0,
    )

col1, col2, col3 = st.columns(3)

with col1:
    posts_per_month = st.selectbox(
        "How many posts per month?",
        options=[2, 4, 6, 8],
        index=1,
    )

with col2:
    content_mix = st.multiselect(
        "What content types do you want?",
        options=list(TITLE_TEMPLATES.keys()),
        default=list(TITLE_TEMPLATES.keys()),
    )

with col3:
    difficulty_pref = st.multiselect(
        "Keyword difficulty preference:",
        options=['🟢 Easy', '🟡 Medium', '🔴 Hard'],
        default=['🟢 Easy', '🟡 Medium'],
        help="Easy = best for new blogs"
    )

st.divider()

generate_btn = st.button(
    "✨ Generate My Blog Plan",
    use_container_width=False,
    disabled=not bool(blog_topic)
)

if not blog_topic:
    st.info("👆 Type your blog topic above to get started!")

# ════════════════════════════════════════════
# GENERATE PLAN
# ════════════════════════════════════════════
if generate_btn and blog_topic:

    topic_clean = blog_topic.strip().title()

    # Find related keywords
    topic_words  = blog_topic.lower().split()
    related_mask = keywords['keyword'].apply(
        lambda x: any(word in x.lower() for word in topic_words)
    )
    related_kw = keywords[related_mask]

    if difficulty_pref:
        related_kw = related_kw[
            related_kw['difficulty_label'].isin(difficulty_pref)
        ]

    if len(related_kw) < posts_per_month:
        extra_kw = keywords[
            keywords['difficulty_label'].isin(
                difficulty_pref if difficulty_pref
                else ['🟢 Easy', '🟡 Medium']
            )
        ].sort_values('opportunity_score', ascending=False)
        related_kw = pd.concat([related_kw, extra_kw]).drop_duplicates()

    related_kw = related_kw.sort_values(
        'opportunity_score', ascending=False
    ).reset_index(drop=True)

    # Generate plan
    custom_plan   = []
    if not content_mix:
        content_mix = list(TITLE_TEMPLATES.keys())

    content_cycle = itertools.cycle(content_mix)
    keyword_cycle = itertools.cycle(related_kw.itertuples())

    for month_num in range(1, 4):
        for week in range(1, posts_per_month + 1):
            kw_row       = next(keyword_cycle)
            content_type = next(content_cycle)
            template     = random.choice(TITLE_TEMPLATES[content_type])
            title        = template.format(topic=topic_clean)

            if week % 2 == 0:
                title = template.format(topic=kw_row.keyword.title())

            custom_plan.append({
                'month'           : f'Month {month_num}',
                'week'            : f'Week {week}',
                'title'           : title,
                'keyword'         : kw_row.keyword,
                'monthly_searches': kw_row.monthly_searches,
                'difficulty'      : kw_row.difficulty_label,
                'opportunity'     : kw_row.opportunity_score,
                'audience'        : target_audience,
                'content_type'    : content_type,
                'niche'           : kw_row.niche,
            })

    df_plan = pd.DataFrame(custom_plan)

    # ── SUCCESS HEADER ───────────────────────
    st.success(f"✅ Your 3 month blog plan for **{topic_clean}** is ready!")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Posts",           len(df_plan))
    with col2:
        st.metric("Target Audience",       target_audience)
    with col3:
        st.metric("Posts Per Month",       posts_per_month)
    with col4:
        avg_opp = round(df_plan['opportunity'].mean(), 1)
        st.metric("Avg Opportunity Score", f"{avg_opp}/100")

    st.divider()

    # ── MONTH BY MONTH ───────────────────────
    for month_num in range(1, 4):
        month_label = f'Month {month_num}'
        month_posts = df_plan[df_plan['month'] == month_label]

        st.markdown(f"### 📅 {month_label}")

        for _, post in month_posts.iterrows():
            with st.expander(f"📄 {post['week']} — {post['title']}"):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Target Keyword",    post['keyword'])
                with col2:
                    st.metric("Monthly Searches",  f"{post['monthly_searches']:,}")
                with col3:
                    st.metric("SEO Difficulty",    post['difficulty'])
                with col4:
                    st.metric("Opportunity Score", f"{post['opportunity']}/100")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"**Content Type:** {post['content_type']}")
                with col2:
                    st.markdown(f"**Audience:** {post['audience']}")
                with col3:
                    st.markdown(f"**Niche:** {post['niche']}")

                tips = {
                    'Beginner Guide' : "💡 Start with a simple definition. Use analogies. Avoid jargon.",
                    'How To'         : "💡 Use numbered steps. Include screenshots or examples if possible.",
                    'Listicle'       : "💡 Keep each point short. Bold the key idea of each item.",
                    'Problem Solver' : "💡 Start with the pain point. Empathise before giving solutions.",
                    'Practical'      : "💡 Focus on real examples. Make it immediately actionable.",
                }
                st.info(tips.get(post['content_type'], "💡 Write clearly and simply."))

        st.divider()

    # ── OVERVIEW CHART ───────────────────────
    st.markdown("### 📊 Your Plan At A Glance")

    fig = px.bar(
        df_plan,
        x='week',
        y='opportunity',
        color='content_type',
        facet_col='month',
        hover_name='title',
        hover_data={
            'keyword'         : True,
            'monthly_searches': ':,',
            'difficulty'      : True,
        },
        labels={
            'opportunity' : 'Opportunity Score',
            'week'        : 'Week',
            'content_type': 'Content Type',
        },
        title=f'3 Month Content Plan — {topic_clean} for {target_audience}',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(
        height        = 400,
        plot_bgcolor  = '#f8f9fa',
        paper_bgcolor = 'white',
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ── CONTENT MIX PIE ──────────────────────
    st.markdown("### 🥧 Content Mix")

    content_counts         = df_plan['content_type'].value_counts().reset_index()
    content_counts.columns = ['Content Type', 'Count']

    fig2 = px.pie(
        content_counts,
        names  = 'Content Type',
        values = 'Count',
        title  = 'Your Content Type Distribution',
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole   = 0.4,
    )
    fig2.update_layout(
        height        = 350,
        paper_bgcolor = 'white',
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # ── WRITING TIPS ─────────────────────────
    st.markdown("### 💡 Tips For Your Blog")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **📝 General Writing Tips:**
        - Write for your audience not for search engines
        - Use short paragraphs — 2 to 3 sentences maximum
        - Add a clear call to action at the end of every post
        - Include at least one image per post
        - Aim for 800 to 1200 words per post to start
        """)
    with col2:
        st.markdown(f"""
        **🎯 Tips for {target_audience}:**
        - Use simple everyday language — no jargon
        - Start each post with a relatable problem or question
        - Give practical real life examples they can use today
        - End with one clear next step they can take
        - Share your posts in communities where {target_audience} gather
        """)

    st.divider()

    # ── DOWNLOADS ────────────────────────────
    st.markdown("### 📥 Download Your Plan")

    col1, col2 = st.columns(2)

    with col1:
        csv = df_plan.to_csv(index=False)
        st.download_button(
            label     = "⬇️ Download Plan as CSV",
            data      = csv,
            file_name = f"blog_plan_{blog_topic.replace(' ','_')}.csv",
            mime      = "text/csv",
            use_container_width=True
        )

    with col2:
        with st.spinner("Preparing PDF..."):
            plan_pdf = generate_plan_pdf(
                df_plan, topic_clean,
                target_audience, posts_per_month
            )
        st.download_button(
            label     = "⬇️ Download Plan as PDF",
            data      = plan_pdf,
            file_name = f"blog_plan_{blog_topic.replace(' ','_')}.pdf",
            mime      = "application/pdf",
            use_container_width=True
        )

    st.session_state['blog_plan'] = df_plan

# ── FOOTER ───────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem; padding:20px'>
        NicheIQ — Blog plans powered by real keyword and audience data
    </div>
""", unsafe_allow_html=True)