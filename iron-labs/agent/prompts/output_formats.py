"""Output format templates keyed by question category.

The synthesizer is given the template matching the planner's classification
so it consistently produces eval-rubric-friendly output.
"""

FORMATS = {
    "lookup": (
        "Format guidance:\n"
        "  - State the answer in a complete sentence including the company name and ticker.\n"
        "  - If the question is a 'who/what/when/where' lookup, repeat key proper nouns.\n"
        "  - End with: 'Conclusion: <one-sentence direct answer>.'\n"
    ),
    "single_calc": (
        "Format guidance:\n"
        "  - Show all input values used with their units (e.g. '2024 revenue: $X,XXX million').\n"
        "  - Show the formula explicitly.\n"
        "  - Show the final result on its own line in the form: '<metric>: XX.XX%'.\n"
        "  - End with a 'Conclusion:' line.\n"
    ),
    "multi_company_comparison": (
        "Format guidance:\n"
        "  - For each company, give the metric on its own line: '<TICKER> <metric> was XX.XX%'.\n"
        "  - Then a line: 'Rank order (highest to lowest): A > B > C > D'.\n"
        "  - If multiple metrics are compared, repeat the rank-order line for each.\n"
        "  - State whether rank orders are correlated/the same.\n"
        "  - End with 'Conclusion:' line.\n"
    ),
    "ma_analysis": (
        "Format guidance:\n"
        "  - Number sub-parts (i), (ii), (iii) matching the question.\n"
        "  - For each: state inputs, formula, and result with units ($M / % / x multiple).\n"
        "  - Include announced premium, deal value, synergies as $ AND % of relevant baseline.\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "lbo_dcf_model": (
        "Format guidance:\n"
        "  - List Sources & Uses, Sponsor Equity, Exit EV, Exit Equity, IRR, MOIC \u2014 each on own line.\n"
        "  - Show projection assumptions (growth %, margin %, tax %, leverage x).\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "guidance_beat_miss": (
        "Format guidance:\n"
        "  - State guidance range (low end / high end).\n"
        "  - State actual reported figure.\n"
        "  - State beat or miss in bps: 'XX bps beat from low end' / 'XX bps miss from high end'.\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "period_change": (
        "Format guidance:\n"
        "  - State value in prior period, value in current period.\n"
        "  - State delta in absolute terms AND in bps if a rate/percent.\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "segment_breakdown": (
        "Format guidance:\n"
        "  - List each segment with revenue / EBITDA / margin and % of total.\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "qualitative": (
        "Format guidance:\n"
        "  - Cite specific evidence from the filing (e.g., 'per the FY2024 10-K risk factors').\n"
        "  - Preserve significant terminology verbatim from the source.\n"
        "  - End with 'Conclusion:'.\n"
    ),
    "other": (
        "Format guidance:\n"
        "  - Include every number with units.\n"
        "  - Answer every sub-part of the question.\n"
        "  - End with 'Conclusion:'.\n"
    ),
}


def get_format(category: str) -> str:
    return FORMATS.get(category, FORMATS["other"])
