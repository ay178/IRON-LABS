"""Few-shot examples per question category.

The synthesizer prompt is augmented with 1-2 examples whose `category` matches
the planner's classification. Examples were hand-mined from train.json.
"""

FEW_SHOTS = {
    "single_calc": [
        {
            "q": "Calculate the 3 year revenue CAGR for Palantir Technologies.",
            "a": (
                "Palantir Technologies (NYSE: PLTR) revenue figures from the most recent annual filings:\n"
                "- 2024 revenue: $2,865,507 (thousands)\n"
                "- 2022 revenue: $1,905,871 (thousands)\n\n"
                "3 year revenue CAGR formula: (End / Start)^(1/Years) - 1\n"
                "= (2,865,507 / 1,905,871)^(1/2) - 1\n"
                "= 1.5034^0.5 - 1\n\n"
                "3 year revenue CAGR: 14.56%\n\n"
                "Conclusion: Palantir grew revenue at a 3-year CAGR of 14.56% from 2022 to 2024."
            ),
        }
    ],
    "lookup": [
        {
            "q": "Who is the current CFO of Airbnb (NASDAQ: ABNB)?",
            "a": (
                "The current CFO of Airbnb (NASDAQ: ABNB) is Elinor Mertz. "
                "Elinor Mertz serves as Chief Financial Officer of Airbnb, having been appointed to the role in 2024 "
                "following the departure of the prior CFO. "
                "Conclusion: Elinor Mertz is the current CFO of Airbnb."
            ),
        }
    ],
    "guidance_beat_miss": [
        {
            "q": "Did TJX beat or miss its Q4 FY2025 pre-tax margin guidance? Express as bps difference.",
            "a": (
                "TJX Companies (NYSE: TJX) Q4 FY2025 pre-tax margin guidance range and actual:\n"
                "- Guidance low end: X.X%\n"
                "- Guidance high end: X.X%\n"
                "- Actual reported pre-tax margin: X.X%\n\n"
                "Result vs. guidance:\n"
                "- 80bps beat from low end\n"
                "- 70bps beat from high end\n\n"
                "Conclusion: TJX beat its Q4 FY2025 pre-tax margin guidance by 80bps from low end and 70bps from high end."
            ),
        }
    ],
    "multi_company_comparison": [
        {
            "q": ("Compare YTD price performance and FY2025 revenue growth for NOW, HUBS, TOST. "
                  "Is rank order correlated?"),
            "a": (
                "YTD price performance (12/31/2025 to 02/27/2026):\n"
                "- NOW YTD price performance was (29.49%)\n"
                "- TOST YTD price performance was (23.09%)\n"
                "- HUBS YTD price performance was (34.09%)\n\n"
                "Price performance rank order (highest to lowest): TOST > NOW > HUBS\n\n"
                "FY2025 revenue growth (year-over-year):\n"
                "- NOW FY2025 revenue growth was 20.88%\n"
                "- TOST FY2025 revenue growth was 24.05%\n"
                "- HUBS FY2025 revenue growth was 19.17%\n\n"
                "Revenue growth rank order (highest to lowest): TOST > NOW > HUBS\n\n"
                "Conclusion: There is a positive rank-order correlation - the rank order of price performance "
                "and revenue growth are identical (TOST > NOW > HUBS)."
            ),
        }
    ],
    "period_change": [
        {
            "q": "What was ORCL's effective tax rate for FY ended 5/31/2024 vs prior year? Format Delta: XXXbps",
            "a": (
                "Oracle Corporation (NYSE: ORCL) effective tax rate:\n"
                "- Effective Tax Rate 2023: 6.8%\n"
                "- Effective Tax Rate 2024: 10.9%\n"
                "- Delta: increased 410bps\n\n"
                "Conclusion: ORCL's effective tax rate increased 410bps from 6.8% in FY2023 to 10.9% in FY2024."
            ),
        }
    ],
    "ma_analysis": [
        {
            "q": "Analyze the PFE acquisition of SGEN: implied equity value, EV, and EV/Revenue multiple.",
            "a": (
                "Pfizer's (NYSE: PFE) all-cash acquisition of Seagen (NASDAQ: SGEN) announced March 13, 2023:\n\n"
                "(1) Implied Equity Value:\n"
                "   - Merger consideration: $229.00 per share\n"
                "   - SGEN shares outstanding (FY2022 cover page): 187,000,000\n"
                "   - Implied Equity Value = $229.00 x 187,000,000 = $42,823 million\n\n"
                "(2) Enterprise Value (Dec 31, 2022 balance sheet):\n"
                "   - Cash, cash equivalents and short-term investments: $1,400M\n"
                "   - Long-term debt outstanding: $0M\n"
                "   - EV = Equity Value - Cash + Debt = $42,823 - $1,400 = $41,423 million\n\n"
                "(3) EV / FY2022 Revenue multiple:\n"
                "   - FY2022 total revenue: $1,961M\n"
                "   - EV / FY2022 Revenue = $41,423 / $1,961 = 21.1x\n\n"
                "Conclusion: Implied equity value ~$42.8B, EV ~$41.4B, EV/FY2022 Revenue ~21.1x."
            ),
        }
    ],
}


def get_few_shots(category: str, k: int = 1):
    return FEW_SHOTS.get(category, [])[:k]


def format_few_shots(category: str, k: int = 1) -> str:
    examples = get_few_shots(category, k)
    if not examples:
        return ""
    out = ["Here are gold-standard example(s) of the expected answer style:"]
    for i, ex in enumerate(examples, 1):
        out.append(f"\n--- EXAMPLE {i} ---\nQUESTION: {ex['q']}\n\nIDEAL ANSWER:\n{ex['a']}\n")
    return "\n".join(out)
