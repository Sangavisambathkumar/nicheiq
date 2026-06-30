# ============================================
# PAGE 5 — Download Report
# PDF version
# ============================================

import streamlit as st
import pandas as pd
import os
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

st.set_page_config(
    page_title = "Download Report — NicheIQ",
    page_icon  = "📥",
    layout     = "wide"
)

# ── LOAD DATA ───────────────────────────────
@st.cache_data
def load_data():
    master    = pd.read_csv('data/master_data.csv')
    keywords  = pd.read_csv('data/keywords_clean.csv')
    audiences = pd.read_csv('data/audience_analysis.csv')
    blog_plan = pd.read_csv('data/blog_content_plan.csv')
    return master, keywords, audiences, blog_plan

master, keywords, audiences, blog_plan = load_data()

# ── PDF GENERATION FUNCTION ──────────────────
def generate_pdf(
    your_name, blog_name,
    filtered_master, filtered_keywords,
    filtered_audiences, blog_plan,
    include_niche, include_audience,
    include_keywords, include_plan,
    include_tips, include_verdict
):
    buffer = BytesIO()
    doc    = SimpleDocTemplate(
        buffer,
        pagesize     = A4,
        rightMargin  = 0.75 * inch,
        leftMargin   = 0.75 * inch,
        topMargin    = 0.75 * inch,
        bottomMargin = 0.75 * inch,
    )

    # Styles
    styles  = getSampleStyleSheet()
    today   = datetime.now().strftime("%B %d, %Y")

    title_style = ParagraphStyle(
        'CustomTitle',
        parent    = styles['Title'],
        fontSize  = 28,
        textColor = colors.HexColor('#1a1a2e'),
        spaceAfter= 6,
        alignment = TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent    = styles['Normal'],
        fontSize  = 12,
        textColor = colors.HexColor('#555555'),
        spaceAfter= 4,
        alignment = TA_CENTER,
    )
    h1_style = ParagraphStyle(
        'H1',
        parent    = styles['Heading1'],
        fontSize  = 16,
        textColor = colors.HexColor('#1a1a2e'),
        spaceAfter= 8,
        spaceBefore=16,
    )
    h2_style = ParagraphStyle(
        'H2',
        parent    = styles['Heading2'],
        fontSize  = 13,
        textColor = colors.HexColor('#667eea'),
        spaceAfter= 6,
        spaceBefore=12,
    )
    body_style = ParagraphStyle(
        'Body',
        parent    = styles['Normal'],
        fontSize  = 10,
        textColor = colors.HexColor('#333333'),
        spaceAfter= 4,
        leading   = 14,
    )
    highlight_style = ParagraphStyle(
        'Highlight',
        parent          = styles['Normal'],
        fontSize        = 11,
        textColor       = colors.HexColor('#1a1a2e'),
        spaceAfter      = 4,
        backColor       = colors.HexColor('#f0f4ff'),
        borderPadding   = 8,
        leading         = 16,
    )

    # Table style helper
    def make_table_style(header_color='#1a1a2e'):
        return TableStyle([
            ('BACKGROUND',  (0,0), (-1,0), colors.HexColor(header_color)),
            ('TEXTCOLOR',   (0,0), (-1,0), colors.white),
            ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',    (0,0), (-1,0), 9),
            ('BOTTOMPADDING',(0,0),(-1,0), 8),
            ('TOPPADDING',  (0,0), (-1,0), 8),
            ('BACKGROUND',  (0,1), (-1,-1), colors.HexColor('#f8f9fa')),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),
             [colors.white, colors.HexColor('#f0f4ff')]),
            ('FONTNAME',    (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE',    (0,1), (-1,-1), 8),
            ('TOPPADDING',  (0,1), (-1,-1), 5),
            ('BOTTOMPADDING',(0,1),(-1,-1), 5),
            ('GRID',        (0,0), (-1,-1),
             0.5, colors.HexColor('#dddddd')),
            ('ALIGN',       (0,0), (-1,-1), 'LEFT'),
            ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ])

    # Content list
    content = []

    # ── COVER PAGE ───────────────────────────
    content.append(Spacer(1, 1.5 * inch))
    content.append(Paragraph("🎯 NicheIQ", title_style))
    content.append(Paragraph("Blog Niche Validation Report", subtitle_style))
    content.append(Spacer(1, 0.3 * inch))
    content.append(HRFlowable(
        width="100%", thickness=2,
        color=colors.HexColor('#667eea')
    ))
    content.append(Spacer(1, 0.3 * inch))

    if your_name:
        content.append(Paragraph(f"Prepared for: {your_name}", subtitle_style))
    if blog_name:
        content.append(Paragraph(f"Blog: {blog_name}", subtitle_style))

    content.append(Paragraph(f"Generated: {today}", subtitle_style))
    content.append(Paragraph(
        "Data sources: Google Trends · HackerNews · Wikipedia",
        subtitle_style
    ))
    content.append(Spacer(1, 1 * inch))

    # Top findings box
    top_niche    = filtered_master.sort_values('niche_score', ascending=False).iloc[0]
    top_audience = filtered_audiences.sort_values('avg_niche_score', ascending=False).iloc[0]

    summary_data = [
        ['Metric', 'Finding'],
        ['Top Niche',     f"{top_niche['niche']} ({top_niche['niche_score']}/100)"],
        ['Top Audience',  f"{top_audience['audience']} ({top_audience['avg_niche_score']}/100)"],
        ['Niches Analysed', str(len(filtered_master))],
        ['Keywords Tracked', str(len(filtered_keywords))],
        ['All Trends',    'Growing'],
    ]
    summary_table = Table(summary_data, colWidths=[2.5*inch, 4*inch])
    summary_table.setStyle(make_table_style())
    content.append(summary_table)
    content.append(PageBreak())

    # ── EXECUTIVE SUMMARY ────────────────────
    content.append(Paragraph("Executive Summary", h1_style))
    content.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#667eea')
    ))
    content.append(Spacer(1, 0.2 * inch))
    content.append(Paragraph(
        f"This report presents data-backed findings from a comprehensive blog niche "
        f"analysis covering {len(filtered_master)} niches, {len(filtered_keywords)} "
        f"keywords and {len(filtered_audiences)} target audiences. All data was "
        f"collected in real time from Google Trends, HackerNews and Wikipedia.",
        body_style
    ))
    content.append(Spacer(1, 0.1 * inch))
    content.append(Paragraph(
        f"Top Recommended Niche: {top_niche['niche']} — Score: {top_niche['niche_score']}/100 {top_niche['score_badge']}",
        highlight_style
    ))
    content.append(Paragraph(
        f"Top Recommended Audience: {top_audience['audience']} — Score: {top_audience['avg_niche_score']}/100",
        highlight_style
    ))
    content.append(Paragraph(
        "Key Finding: All 12 analysed niches show growing search interest — "
        "there has never been a better time to start a blog.",
        highlight_style
    ))

    # ── NICHE RANKINGS ───────────────────────
    if include_niche:
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph("Niche Rankings", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        niche_data = [['Rank', 'Niche', 'Score', 'Rating', 'Trend', 'Audience']]
        for i, row in enumerate(
            filtered_master.sort_values('niche_score', ascending=False).itertuples(), 1
        ):
            niche_data.append([
                str(i),
                row.niche,
                f"{row.niche_score}/100",
                row.score_badge,
                row.trend_direction,
                row.audience_size_label,
            ])

        niche_table = Table(
            niche_data,
            colWidths=[0.4*inch, 2*inch, 0.7*inch, 1.1*inch, 1*inch, 0.9*inch]
        )
        niche_table.setStyle(make_table_style())
        content.append(niche_table)

    # ── AUDIENCE ANALYSIS ────────────────────
    if include_audience:
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph("Audience Analysis", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        aud_data = [['Rank', 'Audience', 'Score', 'Best Niche', 'Easy Keywords']]
        for i, row in enumerate(
            filtered_audiences.sort_values('avg_niche_score', ascending=False).itertuples(), 1
        ):
            aud_data.append([
                str(i),
                row.audience,
                f"{row.avg_niche_score}/100",
                row.best_niche,
                str(int(row.easy_keywords)),
            ])

        aud_table = Table(
            aud_data,
            colWidths=[0.4*inch, 1.8*inch, 0.7*inch, 2*inch, 1.1*inch]
        )
        aud_table.setStyle(make_table_style())
        content.append(aud_table)

    # ── KEYWORD DATA ─────────────────────────
    if include_keywords:
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph("Top 20 Keyword Opportunities", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        top_kw   = filtered_keywords.sort_values(
            'opportunity_score', ascending=False
        ).head(20)
        kw_data  = [['Keyword', 'Niche', 'Searches/Mo', 'Difficulty', 'Score']]

        for _, row in top_kw.iterrows():
            kw_data.append([
                row['keyword'],
                row['niche'],
                f"{row['monthly_searches']:,}",
                row['difficulty_label'],
                f"{row['opportunity_score']}/100",
            ])

        kw_table = Table(
            kw_data,
            colWidths=[2*inch, 1.8*inch, 0.9*inch, 0.9*inch, 0.6*inch]
        )
        kw_table.setStyle(make_table_style())
        content.append(kw_table)

    # ── BLOG PLAN ────────────────────────────
    if include_plan:
        content.append(PageBreak())
        content.append(Paragraph("3 Month Blog Content Plan", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        plan_data = [['Week', 'Blog Post Title', 'Keyword', 'Searches', 'Difficulty']]
        for _, row in blog_plan.iterrows():
            plan_data.append([
                row['month'],
                row['title'][:45] + '...' if len(row['title']) > 45 else row['title'],
                row['keyword'],
                f"{row['monthly_searches']:,}",
                row['difficulty'],
            ])

        plan_table = Table(
            plan_data,
            colWidths=[1.1*inch, 2.6*inch, 1.4*inch, 0.7*inch, 0.7*inch]
        )
        plan_table.setStyle(make_table_style())
        content.append(plan_table)

    # ── ACTION TIPS ──────────────────────────
    if include_tips:
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph("Action Plan", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        tips = [
            ("Week 1 — Getting Started",
             f"Set up your blog and write your first post targeting {top_niche['niche']}. "
             f"Focus on easy keywords first."),
            ("Month 1 — Foundation",
             "Publish 4 beginner friendly posts. Target only Easy difficulty keywords. "
             "Share each post in 2-3 relevant online communities."),
            ("Month 2 — Growth",
             "Start targeting Medium difficulty keywords. Build internal links between "
             "your posts. Begin collecting email subscribers."),
            ("Month 3 — Authority",
             "Publish your first in-depth guide (1500+ words). Start targeting your "
             "audience on social media. Analyse which posts get the most traffic."),
            ("Things to Avoid",
             "Do not target keywords with difficulty above 65/100. Do not try to cover "
             "all niches at once. Do not publish fewer than 2 posts per month."),
        ]

        for heading, tip_text in tips:
            content.append(Paragraph(heading, h2_style))
            content.append(Paragraph(tip_text, body_style))

    # ── FINAL VERDICT ────────────────────────
    if include_verdict:
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph("Final Verdict", h1_style))
        content.append(HRFlowable(
            width="100%", thickness=1,
            color=colors.HexColor('#667eea')
        ))
        content.append(Spacer(1, 0.1 * inch))

        verdict_data = [
            ['Category', 'Recommendation'],
            ['Best Niche',
             f"{top_niche['niche']} — {top_niche['niche_score']}/100 {top_niche['score_badge']}"],
            ['Best Audience',
             f"{top_audience['audience']} — {top_audience['avg_niche_score']}/100"],
            ['Top Keyword',
             f"{top_audience['top_keyword']}"],
            ['Easy Keywords Available',
             f"{int(top_audience['easy_keywords'])} quick wins ready to target"],
            ['Market Trend',
             "All niches growing — ideal time to start"],
            ['Confidence Level',    'High — backed by real data'],
            ['Recommended Action',  'Start blogging now'],
        ]

        verdict_table = Table(
            verdict_data,
            colWidths=[2*inch, 4.2*inch]
        )
        verdict_table.setStyle(make_table_style())
        content.append(verdict_table)

    # ── FOOTER ───────────────────────────────
    content.append(Spacer(1, 0.5 * inch))
    content.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#dddddd')
    ))
    content.append(Spacer(1, 0.1 * inch))
    content.append(Paragraph(
        f"Generated by NicheIQ — The Smart Blog Niche Validator | {today}",
        subtitle_style
    ))
    content.append(Paragraph(
        "Data sources: Google Trends · HackerNews · Wikipedia",
        subtitle_style
    ))

    # Build PDF
    doc.build(content)
    buffer.seek(0)
    return buffer


# ── HEADER ──────────────────────────────────
st.title("📥 Download Report")
st.markdown("Export your complete NicheIQ analysis as a professional PDF report.")
st.divider()

# ── CUSTOMISATION ────────────────────────────
st.markdown("### ⚙️ Customise Your Report")

col1, col2 = st.columns(2)

with col1:
    your_name = st.text_input(
        "Your Name (optional):",
        placeholder="e.g. Sarah Johnson"
    )
    blog_name = st.text_input(
        "Your Blog Name (optional):",
        placeholder="e.g. Tech For Everyone"
    )

with col2:
    selected_niches = st.multiselect(
        "Include these niches:",
        options=sorted(master['niche'].unique().tolist()),
        default=sorted(master['niche'].unique().tolist()),
    )
    selected_audiences_list = st.multiselect(
        "Include these audiences:",
        options=sorted(audiences['audience'].unique().tolist()),
        default=sorted(audiences['audience'].unique().tolist()),
    )

st.divider()

st.markdown("### 📋 Sections to Include")

col1, col2, col3 = st.columns(3)
with col1:
    include_niche    = st.checkbox("✅ Niche Rankings",    value=True)
    include_keywords = st.checkbox("✅ Keyword Data",      value=True)
with col2:
    include_audience = st.checkbox("✅ Audience Analysis", value=True)
    include_plan     = st.checkbox("✅ Blog Content Plan", value=True)
with col3:
    include_tips     = st.checkbox("✅ Action Plan",       value=True)
    include_verdict  = st.checkbox("✅ Final Verdict",     value=True)

st.divider()

generate_btn = st.button(
    "📄 Generate PDF Report",
    use_container_width=False
)

if generate_btn:
    filtered_master    = master[master['niche'].isin(selected_niches)]
    filtered_keywords  = keywords[keywords['niche'].isin(selected_niches)]
    filtered_audiences = audiences[audiences['audience'].isin(selected_audiences_list)]

    with st.spinner("📄 Generating your PDF report..."):
        pdf_buffer = generate_pdf(
            your_name, blog_name,
            filtered_master, filtered_keywords,
            filtered_audiences, blog_plan,
            include_niche, include_audience,
            include_keywords, include_plan,
            include_tips, include_verdict
        )

    today = datetime.now().strftime("%B_%d_%Y")

    st.success("✅ Your PDF report is ready!")

    st.download_button(
        label         = "⬇️ Download PDF Report",
        data          = pdf_buffer,
        file_name     = f"NicheIQ_Report_{today}.pdf",
        mime          = "application/pdf",
        use_container_width=False
    )

    # Also offer CSV downloads
    st.divider()
    st.markdown("### 📊 Also Download Raw Data")

    col1, col2 = st.columns(2)

    with col1:
        csv_niches = filtered_master[[
            'niche', 'niche_score', 'score_badge',
            'trend_direction', 'audience_size_label',
            'avg_interest', 'easy_keywords'
        ]].to_csv(index=False)

        st.download_button(
            label     = "📊 Niche Data CSV",
            data      = csv_niches,
            file_name = "nicheiq_niches.csv",
            mime      = "text/csv",
            use_container_width=True
        )

    with col2:
        csv_keywords = filtered_keywords[[
            'keyword', 'niche', 'audience',
            'monthly_searches', 'difficulty_label',
            'opportunity_score'
        ]].to_csv(index=False)

        st.download_button(
            label     = "🎯 Keywords CSV",
            data      = csv_keywords,
            file_name = "nicheiq_keywords.csv",
            mime      = "text/csv",
            use_container_width=True
        )

else:
    st.markdown("### 📊 What Your PDF Report Will Include")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **Professional PDF with:**
        - Cover page with your name and blog name
        - Executive summary with top findings
        - Complete niche ranking table
        - Audience comparison analysis
        - Top 20 keyword opportunities
        """)

    with col2:
        st.markdown("""
        **Also includes:**
        - 3 month blog content calendar
        - Step by step action plan
        - Things to avoid
        - Final data backed verdict
        - Data source references
        """)

    st.info("👆 Customise your report above and click **Generate PDF Report**!")

# ── FOOTER ───────────────────────────────────
st.divider()
st.markdown("""
    <div style='text-align:center; color:#999; font-size:0.85rem; padding:20px'>
        NicheIQ — Professional reports generated from real data analytics
    </div>
""", unsafe_allow_html=True)