"""CLI: run the agent on a single question or a JSON dataset.

Usage:
  python -m scripts.run_agent --question "What is ...?"
  python -m scripts.run_agent --dataset data/train.json --limit 10 --score
"""
import argparse
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.orchestrator import answer_batch  # noqa: E402


async def _run(args):
    if args.question:
        inputs = [args.question]
        expected = [None]
    else:
        with open(args.dataset) as f:
            rows = json.load(f)
        if args.limit:
            rows = rows[:args.limit]
        inputs = [r["input"] for r in rows]
        expected = [r.get("answer") for r in rows]

    t0 = time.time()
    preds = await answer_batch(inputs)
    dt = time.time() - t0
    print(f"\nRan {len(preds)} predictions in {dt:.1f}s ({dt/len(preds):.1f}s/q)\n")

    if args.score:
        from eval.eval import score
        total = 0.0
        for q, e, p in zip(inputs, expected, preds):
            if not e:
                continue
            s = score(e, p)
            total += s
            print(f"[{s:.2f}]  {q[:90]}")
            print(f"        --> {p[:200].replace(chr(10), ' ')}\n")
        n = sum(1 for e in expected if e)
        print(f"\nAverage score: {total/max(1,n):.3f}  (over {n} questions)")
    else:
        for q, p in zip(inputs, preds):
            print("Q:", q[:120])
            print("A:", p[:600])
            print("-" * 70)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", type=str)
    ap.add_argument("--dataset", type=str)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--score", action="store_true")
    args = ap.parse_args()
    if not args.question and not args.dataset:
        ap.error("Provide --question or --dataset")
    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
