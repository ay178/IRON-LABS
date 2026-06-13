# QUORUM
## *The AI Boardroom for Financial Intelligence*

### AIOPL Track 1 - Iron Labs Hackathon Submission

---

## What is Quorum?

**Quorum** convenes a virtual boardroom of 5 specialised AI analysts to answer
complex SEC-filing / equity-research / M&A questions.  Where a single LLM call
guesses, Quorum's PLANNER → RESEARCHER → CALCULATOR → SYNTHESIZER → CRITIC
pipeline composes them into a deterministic, eval-rubric-friendly answer.

Branded for the hackathon as **"The AI Boardroom for Financial Intelligence"**.

---

## Quick Start (5 minutes)

```bash
# 1. Install
cd iron-labs
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure your key
cp .env.example .env
# Edit .env: paste your IRONLABS_API_KEY

# 3. (NEW) Auto-detect the working endpoint/protocol
python -m scripts.diagnose
# This will probe the hackathon endpoints and tell you exactly
# which IRONLABS_BASE_URL + IRONLABS_PROTOCOL combo works for your key.
# Copy the suggested two lines into .env when it finds one.

# 4. Smoke test on a single question
python -m scripts.run_agent --question "What is the 3 year revenue CAGR for Palantir?"

# 5. Score on first 10 train questions
python -m scripts.run_agent --dataset data/train.json --limit 10 --score

# 6. Generate the final submission for the leaderboard
python -m scripts.generate_submission
# -> writes submissions/submission_final.json
```

---

## Project Architecture

```
         +----------------+
         |   QUESTION     |
         +-------+--------+
                 v
  +--------------------+
  |   ORCHESTRATOR     |
  +---+----+----+--+---+
      |    |    |  |
      v    v    v  v
   PLAN  RESCH CALC SYNTH --> CRITIC --(revise)--> FINAL ANSWER
           |
           +-> tools/ (sec_fetch, stock_price, web_search, calculator, retrieval)
```

Each sub-agent has its own optimised role prompt encoding the *eval.py* rubric
rules (exact numbers, units, ranks, per-sub-part coverage, etc.). The CALCULATOR
agent never lets the LLM do arithmetic - it routes everything through
`tools/calculator.py` (sympy) to eliminate decimal errors.

---

## Key Optimizations vs Baseline

| Layer | Baseline | Quorum v3 |
|---|---|---|
| LLM call | 1 single-shot | 4-stage pipeline + critic |
| Prompt | Generic analyst | Role-tuned + few-shot + eval-rubric-aware |
| Math | LLM does it | `sympy` calculator tool |
| Facts | LLM knowledge only | SEC EDGAR + yfinance + Tavily + RAG |
| Reliability | None | Self-consistency vote + critic revision |
| Output | Free-form | Per-category template (ranks, units, conclusions) |

---

## Folder Map

```
agent/          core agent (orchestrator, sub-agents, prompts, tools, llm client)
data/           train.json + test.json + cache
eval/           official eval.py + extended scoring
scripts/        CLI: run_agent, generate_submission, build_cache, diagnose
submissions/    generated submission.json files
experiments/    traces + ablation logs
docs/           ARCHITECTURE, OPTIMIZATIONS, PROMPT_EVOLUTION
```

---

## Hackathon Compatibility

Root-level `agent.py` keeps the baseline-compatible
`run_batch(inputs: list[str], api_key: str) -> list[str]` signature so the
hackathon harness can run it identically to the baseline file.
