# 📡 NicheIQ — The Smart Blog Niche Validator

A multi-page Streamlit dashboard that helps aspiring bloggers and content creators find a niche worth writing in — backed by real data from Google Trends, Hacker News, and Wikipedia, not guesswork.

## Overview

Picking a blog niche is usually a gut-feel decision. NicheIQ replaces the guessing with data: it scores niches on search interest, online community engagement, and audience size, then turns that into a single, easy-to-read **Niche Score** — plus a ready-to-use content plan for whichever niche you pick.

## Features

| Page | What it does |
|---|---|
| 🔍 **Niche Explorer** | Browse all 12 pre-analysed niches with scores, trends, and keywords. Filter by rating and difficulty. |
| 👥 **Audience Analyser** | Compare up to 4 target audiences side by side, including live custom audience scoring. |
| 🎯 **Keyword Finder** | Search any topic for live keyword suggestions, or browse all 60 pre-researched keywords. |
| 📝 **Blog Planner** | Type any topic and get a full 3-month content calendar with blog titles, downloadable as a PDF. |
| 📥 **Download Report** | Export your complete analysis as a professional, personalized PDF report. |
| 🔎 **Custom Niche Scorer** | Type any niche and get an instant, live-scored analysis with a radar chart and blog post ideas. |

## Data Sources

NicheIQ combines three real, independent signals rather than relying on any single source:

- **📈 Google Trends** (via `pytrends`) — 12 months of search interest per niche (636 weekly readings), used to determine if interest is growing, stable, or declining.
- **💬 Hacker News** — community engagement scores from real discussion threads (697 posts analysed), as a signal for how actively people talk about a topic online.
- **📖 Wikipedia** — annual page view counts (36 articles tracked), used as a proxy for overall audience size worldwide.

These are combined into a single **Niche Score (0–100)** with a badge rating (e.g. ⭐ Strong, 🟢 Solid), alongside keyword opportunity scores and audience-size classifications.

## Live Scoring Engine

Beyond the 12 pre-analysed niches, the **Custom Niche Scorer** and **Audience Analyser** pages run a live scoring pipeline (`utils/live_search.py`) against any niche or audience typed in:

1. Builds a small set of search queries around the input (e.g. `"{niche} for beginners"`, `"{niche} tips"`)
2. Pulls 12 months of live Google Trends data for those queries
3. Scores interest level, trend direction, and estimated competition
4. Produces an opportunity score, badge rating, suggested keywords, and blog post ideas — all in real time

## Tech Stack

- **Streamlit** — multi-page dashboard UI
- **pytrends** — unofficial Google Trends API client
- **pandas / NumPy** — data processing
- **Plotly / Matplotlib / Seaborn** — charts and visualizations (including radar charts)
- **ReportLab** — PDF report generation

## Project Structure

```
├── Home.py                          # Landing page & project overview
├── pages/
│   ├── 1_🔍_Niche_Explorer.py
│   ├── 2_👥_Audience_Analyser.py
│   ├── 3_🎯_Keyword_Finder.py
│   ├── 4_📝_Blog_Planner.py
│   ├── 5_📥_Download_Report.py
│   └── 6_🔎_Custom_Niche_Scorer.py
├── utils/
│   └── live_search.py               # Live Google Trends scoring engine
├── data/                            # Pre-processed datasets (Trends, HN, Wikipedia, keywords)
├── assets/                          # Pre-generated chart images
└── requirements.txt
```

## Getting Started

```bash
git clone https://github.com/Sangavisambathkumar/nicheiq.git
cd nicheiq
pip install -r requirements.txt
streamlit run Home.py
```

The app opens in your browser with sidebar navigation across all six pages.

## Project At a Glance

- **12** niches analysed
- **60** keywords tracked
- **7** target audiences compared
- **3** independent real-world data sources

## Contributors

Built by Sangavi Sambath Kumar.
