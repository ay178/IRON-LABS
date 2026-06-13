# QUORUM
## *The AI Boardroom for Financial Intelligence*

[![AIOPL Track 1](https://img.shields.io/badge/AIOPL-Track%201-orange)]()
[![Multi-Agent](https://img.shields.io/badge/AI-Multi--Agent-blue)]()
[![Python](https://img.shields.io/badge/Python-3.10+-green)]()
[![License](https://img.shields.io/badge/License-MIT-yellow)]()

---

## What is Quorum?

**Quorum** convenes a virtual boardroom of **5 specialised AI analysts** to answer
complex SEC-filing / equity-research / M&A questions. Where a single LLM call
guesses, Quorum's pipeline composes their independent analyses into a
deterministic, eval-rubric-friendly answer.

Built for the **Iron Labs AIOPL Track 1 Hackathon** — the dataset is enterprise
financial Q&A, evaluated via numeric + keyword rubric matching.

---

## Live Results

```
✅ Train avg score (n=5):  0.717  (71.7%)
✅ Test submission:        23 / 23 answers (zero "unknown")
⚡ Time per question:      6.7s (parallel)
✨ Perfect 1.00 scores:    2 / 5 train samples (multi-company comparison + AMD guidance)
```

---

## Architecture

```
  +---------------+
  |   Question    |
  +-------+-------+
          v
  +---------------+
  | Orchestrator  |
  +-------+-------+
          v
  PLANNER --> RESEARCHER --> CALCULATOR --> SYNTHESIZER --> CRITIC --(revise)--> ANSWER
                  |              |              ^
                  v              v              |
              [tools]        [sympy]            |
              SEC EDGAR      math eval     [output format
              yfinance       no LLM         per category]
              Tavily         arithmetic
              ChromaDB
```

Each sub-agent has a role-tuned system prompt encoding the official `eval.py`
rubric rules (exact numbers, units, ranks, sub-part coverage). The CALCULATOR
agent never lets the LLM do arithmetic - all math is routed through sympy.

---

## Key Optimizations vs Baseline

| Layer | Baseline | Quorum |
|---|---|---|
| LLM call | 1 single-shot | 4-stage pipeline + critic |
| Prompt | Generic analyst | Role-tuned + few-shot + rubric-aware |
| Math | LLM does it | Routed via `sympy` calculator |
| Facts | LLM knowledge only | SEC EDGAR + yfinance + Tavily + RAG |
| Reliability | None | Critic revision loop + auto provider fallback |
| Output format | Free-form | Per-category template (numbers + units + ranks + conclusion) |
| Provider | Iron Labs only | **Dual-mode**: Iron Labs primary, GPT-4o fallback |

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/quorum.git
cd quorum

# 2. Setup
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env: paste IRONLABS_API_KEY (and optionally EMERGENT_LLM_KEY for fallback)

# 4. Smoke test
python -m scripts.run_agent --question "What is the 3 year revenue CAGR for Palantir?"

# 5. Score on train subset
python -m scripts.run_agent --dataset data/train.json --limit 10 --score

# 6. Generate final submission
python -m scripts.generate_submission
# -> writes submissions/submission_final.json
```

---

## Folder Structure

```
quorum/
├── agent.py                  Baseline-compatible entry point (run_batch signature)
├── agent/                    Core agent code
│   ├── orchestrator.py       5-stage pipeline routing
│   ├── config.py             All tunable knobs
│   ├── agents/               Planner, Researcher, Calculator, Synthesizer, Critic
│   ├── prompts/              System prompts, few-shot bank, output formats, versions
│   ├── tools/                SEC, yfinance, web search, calculator, RAG
│   └── llm/                  Iron Labs + Emergent client w/ auto-fallback
├── eval/                     Evaluation harness
│   ├── eval.py               Official rubric scorer
│   ├── runner.py             Batch runner + scorer (Member 2)
│   └── results/              Run history
├── data/                     Datasets
│   ├── train.json            140 Q&A pairs with rubrics
│   ├── test.json             23 hidden test questions
│   └── cache/                SEC/price/search caches (gitignored)
├── scripts/                  CLI utilities
│   ├── run_agent.py          Question or dataset runner
│   ├── generate_submission.py
│   └── build_cache.py        Pre-warm SEC + price cache
├── submissions/              Generated submission_final.json
├── experiments/              Trace logs + ablation experiments
├── docs/                     Architecture, optimization log, pitch
├── dashboard/                Next.js dashboard (Member 4) - optional
├── requirements.txt
├── .env.example
├── LICENSE
└── README.md
```

---

## Team

| Member | Role | Owned Folders |
|---|---|---|
| Member 1 | Agentic Core | `agent/`, `submissions/` |
| Member 2 | Eval & Optimization | `eval/`, `experiments/` |
| Member 3 | Data & Tools | `agent/tools/`, `data/cache/` |
| Member 4 | Dashboard, Docs & Pitch | `dashboard/`, `docs/` |

See [CONTRIBUTING.md](./CONTRIBUTING.md) for branch strategy and merge protocol.

---

## License

MIT — see [LICENSE](./LICENSE).
