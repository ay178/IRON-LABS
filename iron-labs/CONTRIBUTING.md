# Contributing to Quorum

Quorum is a 4-person team project. This file explains how each member's work
integrates into the unified repo.

---

## Branch Strategy

```
main                  Stable, judge-facing. Only merged via PR.
├─ feat/agent-v3      Member 1 - new prompts, orchestrator changes
├─ feat/eval          Member 2 - eval/runner.py, failure analysis
├─ feat/tools         Member 3 - tools/, cache, RAG
└─ feat/dashboard     Member 4 - dashboard, docs, pitch
```

Each member works on their own `feat/*` branch and opens a PR into `main`.

---

## Member 1 (Agentic Core) - Bhavya

**Owns:** `agent/`, `submissions/`, root `agent.py`

**Workflow:**
```bash
git checkout -b feat/agent-v3
# ... edit prompts, orchestrator, sub-agents ...
python -m scripts.run_agent --dataset data/train.json --limit 10 --score
git add agent/ submissions/
git commit -m "feat(agent): improve synthesizer prompt for M&A questions"
git push origin feat/agent-v3
```

Then open PR → `main`.

---

## Member 2 (Evaluation & Optimization)

**Owns:** `eval/`, `experiments/`

**Tasks (already scaffolded):**
- `eval/runner.py` - run agent on train.json, score, save results
- `eval/scorer.py` - per-category metrics (lookup vs calc vs comparison)
- `eval/failure_analyzer.py` - cluster failing question types
- `eval/ab_compare.py` - compare prompt versions
- `eval/llm_judge.py` - bonus LLM-as-judge
- `experiments/*.md` - markdown log of every optimization run

**Workflow:**
```bash
git checkout -b feat/eval
# ... build eval harness ...
python -m eval.runner --dataset data/train.json --output eval/results/run_v1.json
git add eval/ experiments/
git commit -m "feat(eval): add failure cluster analysis"
git push origin feat/eval
```

---

## Member 3 (Data & Tools)

**Owns:** `agent/tools/`, `data/cache/` (generation, not commit), `data/few_shots_curated.json`

**Tasks (already scaffolded):**
- `agent/tools/sec_fetch.py` - SEC EDGAR fetcher (DONE)
- `agent/tools/stock_price.py` - yfinance prices (DONE)
- `agent/tools/web_search.py` - Tavily search (DONE)
- `agent/tools/calculator.py` - sympy math (DONE)
- `agent/tools/retrieval.py` - ChromaDB RAG (DONE)
- `scripts/build_cache.py` - pre-warm cache (DONE)
- Curate `data/few_shots_curated.json` with hand-picked examples

**Workflow:**
```bash
git checkout -b feat/tools
python -m scripts.build_cache    # populate data/cache/ locally
# ... improve tools, add error handling ...
git add agent/tools/ scripts/build_cache.py data/few_shots_curated.json
git commit -m "feat(tools): SEC EDGAR rate-limit handling"
git push origin feat/tools
```

---

## Member 4 (Dashboard, Docs & Pitch)

**Owns:** `dashboard/`, `docs/`, root `README.md`, demo video

**Tasks:**
- `dashboard/` - Next.js visualisation (trace viewer, score chart, prompt editor)
- `docs/PITCH.md` - 5-min pitch deck content
- `docs/PROMPT_EVOLUTION.md` - v1 → v2 → v3 lineage
- `docs/ARCHITECTURE.md` - diagrams (Mermaid)
- Demo video screencast (3 min)

**Workflow:**
```bash
git checkout -b feat/dashboard
cd dashboard && npm install && npm run dev
# ... build trace viewer ...
git add dashboard/ docs/ README.md
git commit -m "feat(dashboard): live trace viewer + score chart"
git push origin feat/dashboard
```

---

## Merge Protocol

1. Pull latest `main` before starting a feature: `git pull origin main`
2. Run smoke test before committing: `python -m scripts.run_agent --dataset data/train.json --limit 3 --score`
3. Push branch, open PR, request review from one other member
4. Squash-merge into `main` after review
5. **Never** commit `.env`, `.venv/`, `data/cache/`, or `experiments/traces/` (these are gitignored)

---

## Pre-Submission Checklist

Before final hackathon submission:
- [ ] All 4 branches merged into `main`
- [ ] `python -m scripts.run_agent --dataset data/train.json --limit 20 --score` shows >0.6
- [ ] `python -m scripts.generate_submission` produces 21-23 answers (none `unknown`)
- [ ] `docs/OPTIMIZATIONS.md` lists every score-changing improvement
- [ ] `docs/PITCH.md` complete
- [ ] Demo video uploaded (link in README)
- [ ] `submissions/submission_final.json` committed
- [ ] README.md screenshots updated
