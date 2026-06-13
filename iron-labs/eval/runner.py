"""Eval runner stub for Member 2.

Production-ready CLI: runs the agent on a dataset, scores each answer using
the official eval.py rubric, and writes a JSON report.

Usage:
    python -m eval.runner --dataset data/train.json --limit 20 --output eval/results/run_v1.json
    python -m eval.runner --dataset data/test.json   # no scoring (no rubrics for test)
"""
import argparse
import asyncio
import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.orchestrator import answer_batch  # noqa: E402
from eval.eval import score                  # noqa: E402


def categorize(question: str) -> str:
    """Crude categorization. Member 2 can refine with LLM-based classifier."""
    q = question.lower()
    if any(w in q for w in ("cagr", "calculate", "turnover", "margin", "ratio", "return")):
        return "calc"
    if any(w in q for w in ("compare", "rank", "versus", " vs ", "highest", "lowest")):
        return "comparison"
    if any(w in q for w in ("lbo", "dcf", "model", "premium", "acquisition", "merger")):
        return "ma_or_model"
    if any(w in q for w in ("guidance", "beat", "miss", "bps")):
        return "guidance"
    if any(w in q for w in ("who is", "what is the", "current ceo", "current cfo")):
        return "lookup"
    return "other"


async def run(args):
    with open(args.dataset) as f:
        rows = json.load(f)
    if args.limit:
        rows = rows[:args.limit]

    inputs = [r["input"] for r in rows]
    expected = [r.get("answer") for r in rows]

    print(f"Running agent on {len(inputs)} questions...")
    t0 = time.time()
    preds = await answer_batch(inputs)
    dt = time.time() - t0
    print(f"Completed in {dt:.1f}s ({dt/len(preds):.1f}s/q)")

    # Score (only if rubrics present)
    per_question = []
    per_category = defaultdict(list)
    total = 0.0
    scored = 0
    for q, e, p in zip(inputs, expected, preds):
        cat = categorize(q)
        row = {"question": q, "prediction": p, "category": cat}
        if e:
            s = score(e, p)
            row["expected"] = e
            row["score"] = s
            total += s
            scored += 1
            per_category[cat].append(s)
        per_question.append(row)

    avg = total / scored if scored else None
    cat_avg = {c: sum(v)/len(v) for c, v in per_category.items()}

    report = {
        "dataset": args.dataset,
        "n_questions": len(inputs),
        "n_scored": scored,
        "avg_score": avg,
        "per_category_avg": cat_avg,
        "runtime_seconds": dt,
        "results": per_question,
    }

    # Save
    if args.output:
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, "w") as f:
            json.dump(report, f, indent=2)
        print(f"Report -> {args.output}")

    # Print summary
    print("\n===== Summary =====")
    if avg is not None:
        print(f"Average score: {avg:.3f}  (n={scored})")
        print("Per-category:")
        for c, s in sorted(cat_avg.items(), key=lambda x: -x[1]):
            print(f"  {c:15s}  {s:.3f}  (n={len(per_category[c])})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--output", default=None,
                    help="JSON report path, e.g. eval/results/run_v1.json")
    args = ap.parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
