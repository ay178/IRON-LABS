# Iron Labs Financial Intelligence Agent
## AIOPL Track 1 — Hackathon Submission

Branded as **Meeting War Room — Boardroom Intelligence**.

A multi-agent system that simulates an executive financial-analyst boardroom to answer
complex SEC-filing / equity-research questions far better than the single-shot baseline.

---

## Quick Start

```bash
# 1. Install
cd iron-labs
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env and fill in IRONLABS_API_KEY (and optionally TAVILY_API_KEY)

# 3. (Optional) Pre-warm the SEC + price cache for speed
python -m scripts.build_cache

# 4. Run on a single question (smoke test)
python -m scripts.run_agent --question "What is the 3 year revenue CAGR for Palantir Technologies?"

# 5. Run on the full train set + score
python -m scripts.run_agent --dataset data/train.json --score --limit 20

# 6. Generate the final submission for test.json
python -m scripts.generate_submission
# -> writes submissions/submission_final.json
```

---

## What's Optimized vs Baseline

| Layer | Baseline | Our v3 |
|---|---|---|
| LLM call | 1 single-shot | 4-stage pipeline (Plan -> Research -> Calc -> Synth -> Critic) |
| Prompt | Generic analyst | Role-tuned + few-shot + eval-rubric-aware output format |
| Math | LLM does it (error-prone) | Routed through `tools/calculator.py` (sympy) |
| Facts | LLM knowledge only | SEC EDGAR + yfinance + web search + RAG |
| Reliability | None | Self-consistency vote + critic revision loop |
| Output format | Free-form | Template-enforced (numbers + units + ranks) |

---

## Folder Map

```
agent/         - core agent code (orchestrator, sub-agents, tools, llm)
data/          - train.json, test.json, cache
eval/          - official eval.py + extended scorers
scripts/       - CLI: run_agent, generate_submission, build_cache
submissions/   - generated submission.json files
experiments/   - traces + ablation logs
docs/          - architecture, optimization log
```

---

## Hackathon Submission Compatibility

`agent.py` at the repo root keeps the baseline-compatible signature
`run_batch(inputs: list[str], api_key: str) -> list[str]` so organizers can
run it the same way as the baseline.
