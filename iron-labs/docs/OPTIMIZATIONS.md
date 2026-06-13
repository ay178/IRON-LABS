# Optimization Log — What We Improved vs Baseline

This file is the most important judge-facing artifact for the AIOPL track
("depth of optimization"). Append a row for every measurable change you make.

## Baseline
- Model: `qwen/qwen3.5-9b`
- Single LLM call with a generic analyst system prompt.
- No tools, no few-shot, no critic, no self-consistency.
- Score on train subset (n=20): **TBD** (Member 2 to fill in)

## v2 — Improved System Prompt
- Added explicit `eval.py`-aware rules (every number with units, no rounding, repeat entities).
- Asked model to walk through reasoning before final answer.
- Score: **TBD**

## v3 — Multi-Agent Pipeline
- Planner -> Researcher -> Calculator -> Synthesizer -> Critic
- Calculator routes all math through `sympy` (kills LLM arithmetic errors).
- Synthesizer enforces per-category output templates.
- Few-shot examples mined from train.json.
- Score: **TBD**

## v3 + Tools
- Researcher pulls live data from SEC EDGAR + yfinance + Tavily.
- Pre-warmed cache for all train/test tickers.
- Score: **TBD**

## v3 + Self-Consistency
- `SELF_CONSISTENCY_N=3` for numeric questions; LLM-merge with majority-of-numbers heuristic.
- Score: **TBD**
