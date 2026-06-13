# System Architecture

```
╔═════════════════════════════════════════╗
║  agent.py  (baseline-compatible entry point)            ║
╚══════════════════┬══════════════════════════╝
                   v
╔═════════════════════════════════════════╗
║  agent/orchestrator.py                                  ║
║  - mode = single_shot | multi_step | multi_step_tools   ║
╚══════┬═══════┬═══════┬═══════┬════════════════╝
        v          v          v          v
     PLANNER -> RESEARCH -> CALC -> SYNTH -> CRITIC -> (revise)
        |          |          |          |
        |          v          v          \---> uses few_shot_bank + output_formats
        |       TOOLS:   calculator.py
        |       sec_fetch, stock_price,
        |       web_search, retrieval
        v
     prompt classification, sub-questions, tool plan
```

## File-by-file responsibilities

| File | Stage | Owner |
|---|---|---|
| `agent.py` | Hackathon entry-point (baseline contract) | Member 1 |
| `agent/orchestrator.py` | Pipeline routing | Member 1 |
| `agent/agents/*` | The 5 sub-agents | Member 1 |
| `agent/prompts/*` | Prompt library + few-shot + versioning | Member 1 |
| `agent/llm/*` | Iron Labs client, rate limit, self-consistency | Member 1 |
| `agent/tools/calculator.py` | Safe math via sympy | Member 1 / 3 |
| `agent/tools/sec_fetch.py` | EDGAR fetcher + cache | Member 3 |
| `agent/tools/stock_price.py` | yfinance + cache | Member 3 |
| `agent/tools/web_search.py` | Tavily / Serper | Member 3 |
| `agent/tools/retrieval.py` | ChromaDB RAG (optional) | Member 3 |
| `eval/*` | Eval harness | Member 2 |
| `scripts/*` | CLI runners | Member 1 / 4 |
