# ============================================
# NICHEIQ — Live Search Utility
# utils/live_search.py
# Handles live Google Trends API calls
# for custom audience scoring
# ============================================

import time
import pandas as pd
from pytrends.request import TrendReq


def get_live_trend_score(audience: str) -> dict:
    """
    Takes a custom audience string and returns
    a live scored analysis using Google Trends.
    """

    # Build search queries from the audience input
    audience_clean = audience.strip().lower()

    search_queries = [
        f"blog for {audience_clean}",
        f"{audience_clean} tips",
        f"{audience_clean} beginners guide",
        f"how to help {audience_clean}",
        f"{audience_clean} advice",
    ]

    # Only use first 5 (Google Trends limit)
    search_queries = search_queries[:5]

    try:
        pytrends = TrendReq(hl='en-US', tz=360)

        pytrends.build_payload(
            search_queries,
            cat=0,
            timeframe='today 12-m',
            geo='',
            gprop=''
        )

        data = pytrends.interest_over_time()

        if data.empty:
            return _empty_result(audience, "No trend data found")

        # Drop isPartial column
        data = data.drop(columns=['isPartial'], errors='ignore')

        # Calculate scores
        keyword_cols  = [c for c in data.columns if c in search_queries]
        avg_interest  = round(data[keyword_cols].mean().mean(), 1)
        max_interest  = round(data[keyword_cols].max().max(), 1)

        # Trend direction
        half        = len(data) // 2
        first_half  = data[keyword_cols].iloc[:half].mean().mean()
        second_half = data[keyword_cols].iloc[half:].mean().mean()
        change      = round(second_half - first_half, 2)

        if change > 3:    trend = '📈 Growing'
        elif change < -3: trend = '📉 Declining'
        else:             trend = '➡️ Stable'

        # Calculate opportunity score
        if avg_interest >= 60:   interest_score = 35
        elif avg_interest >= 40: interest_score = 28
        elif avg_interest >= 20: interest_score = 20
        elif avg_interest >= 10: interest_score = 12
        else:                    interest_score = 5

        if trend == '📈 Growing':   trend_score = 25
        elif trend == '➡️ Stable':  trend_score = 15
        else:                        trend_score = 5

        # Competition estimate based on interest
        if avg_interest >= 60:   comp_score = 10
        elif avg_interest >= 40: comp_score = 20
        elif avg_interest >= 20: comp_score = 30
        else:                    comp_score = 35

        opportunity_score = min(100, interest_score + trend_score + comp_score)

        # Score badge
        if opportunity_score >= 85:   badge = '🏆 Exceptional'
        elif opportunity_score >= 70: badge = '⭐ Strong'
        elif opportunity_score >= 55: badge = '🟢 Solid'
        elif opportunity_score >= 40: badge = '🟡 Risky'
        else:                         badge = '🔴 Avoid'

        # Generate keyword suggestions
        suggested_keywords = [
            f"{audience_clean} tips for beginners",
            f"how to {audience_clean}",
            f"best guide for {audience_clean}",
            f"{audience_clean} advice 2026",
            f"{audience_clean} resources",
        ]

        # Generate blog post ideas
        blog_ideas = [
            f"Complete Beginner's Guide for {audience.title()}",
            f"Top 10 Tips Every {audience.title()} Should Know",
            f"How AI Can Help {audience.title()} Save Time",
            f"Common Mistakes {audience.title()} Make and How to Avoid Them",
            f"Best Free Tools for {audience.title()} in 2026",
        ]

        return {
            'audience'          : audience,
            'avg_interest'      : avg_interest,
            'max_interest'      : max_interest,
            'trend_direction'   : trend,
            'trend_change'      : change,
            'opportunity_score' : opportunity_score,
            'score_badge'       : badge,
            'suggested_keywords': suggested_keywords,
            'blog_ideas'        : blog_ideas,
            'queries_used'      : search_queries,
            'status'            : 'success',
            'error'             : None,
        }

    except Exception as e:
        return _empty_result(audience, str(e))


def _empty_result(audience: str, error: str) -> dict:
    """Returns empty result when API call fails."""
    return {
        'audience'          : audience,
        'avg_interest'      : 0,
        'max_interest'      : 0,
        'trend_direction'   : '❓ Unknown',
        'trend_change'      : 0,
        'opportunity_score' : 0,
        'score_badge'       : '❓ Unknown',
        'suggested_keywords': [],
        'blog_ideas'        : [],
        'queries_used'      : [],
        'status'            : 'error',
        'error'             : error,
    }