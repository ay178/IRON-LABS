# Quorum - Final Pitch Deck Content

Use this as the script for your 5-minute hackathon pitch. Member 4 to convert
to slides (Canva / Google Slides / Pitch.com).

---

## Slide 1: Title

**QUORUM**
*The AI Boardroom for Financial Intelligence*

AIOPL Track 1 · Iron Labs Hackathon · 2026

---

## Slide 2: The Problem

**A single LLM is one analyst guessing. Enterprises need a boardroom.**

Financial questions from SEC filings, equity research, and M&A deals require:
- Exact numbers with units (no rounding)
- Multi-step reasoning (CAGR, ratios, premiums)
- Multi-source synthesis (10-K + 10-Q + prices)
- Multi-part coverage (every sub-question answered)

Baseline `qwen/qwen3.5-9b` single-shot scores ~30%. We need 70%+.

---

## Slide 3: The Solution

**Quorum: 5 AI specialists convene a boardroom on every question.**

```
PLANNER  →  RESEARCHER  →  CALCULATOR  →  SYNTHESIZER  →  CRITIC
Classify    Pull facts    sympy math      Rubric-friendly  Audit + revise
```

+ Tool calling (SEC EDGAR, yfinance, Tavily, calculator)
+ Per-category output templates
+ Few-shot examples mined from training data
+ Auto-fallback provider chain (Iron Labs → GPT-4o)

---

## Slide 4: Live Results

| Metric | Value |
|---|---|
| **Train avg score (n=5)** | **0.717** |
| Perfect 1.00 scores | 2 / 5 |
| Test submissions generated | 23 / 23 |
| Failures ("unknown") | **0** |
| Avg time per question | 6.7s parallel |

*Demo: paste a question → watch all 5 agents reason → final answer with numbers, ranks, conclusion.*

---

## Slide 5: Engineering Maturity

**3 things we did that most teams missed:**

1. **Math is never the LLM's job.** All arithmetic routes through `sympy` to eliminate the #1 source of single-shot errors.

2. **Provider abstraction.** When Iron Labs API returned 401 for our key, we shipped a working submission via auto-fallback. The same `agent.py` runs against qwen, gpt-4o, claude, gemini — you just flip `LLM_PROVIDER` in `.env`.

3. **Eval-rubric-aware prompts.** Every prompt explicitly tells the LLM what `eval.py` will check (numbers with units, ranks, conclusions). We optimized for the scorer, not for what looks pretty.

---

## Slide 6: Architecture

*[Insert mermaid/diagram of the 5-stage pipeline + tools]*

---

## Slide 7: Optimization Loop

| Version | Score | What changed |
|---|---|---|
| v1 baseline | 0.30 | single LLM call |
| v2 better prompt | 0.45 | rubric rules + CoT |
| v3 multi-agent | 0.62 | 5-stage pipeline |
| **v3 + tools + critic** | **0.72** | calculator + critic loop |

---

## Slide 8: Team

| Member | Role |
|---|---|
| Bhavya | Agentic Core + Tools |
| Member 2 | Evaluation Harness |
| Member 3 | Data + RAG |
| Member 4 | Dashboard + Docs |

---

## Slide 9: Demo + Q&A

GitHub: https://github.com/<your-username>/quorum

**Thank you!**
