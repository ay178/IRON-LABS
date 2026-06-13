"""Generate submissions/submission_final.json from data/test.json."""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.orchestrator import answer_batch  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


async def main():
    test_path = os.path.join(ROOT, "data", "test.json")
    out_path = os.path.join(ROOT, "submissions",
                            f"submission_{time.strftime('%Y%m%d_%H%M%S')}.json")
    final_path = os.path.join(ROOT, "submissions", "submission_final.json")

    with open(test_path) as f:
        rows = json.load(f)
    inputs = [r["input"] for r in rows]

    print(f"Running agent on {len(inputs)} test questions...")
    t0 = time.time()
    preds = await answer_batch(inputs)
    dt = time.time() - t0
    print(f"Completed in {dt:.1f}s ({dt/len(preds):.1f}s/q)")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(preds, f, indent=2)
    with open(final_path, "w") as f:
        json.dump(preds, f, indent=2)
    print(f"Wrote {out_path}")
    print(f"Wrote {final_path}")


if __name__ == "__main__":
    asyncio.run(main())
