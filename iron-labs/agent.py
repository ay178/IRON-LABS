"""Baseline-compatible entry point for the Iron Labs hackathon.

The organizer's harness calls `run_batch(inputs, api_key) -> list[str]`.
This file forwards into our optimized multi-agent orchestrator.

Fallback: if anything goes wrong (missing deps, network, etc.) we fall back
to a single-shot LLM call so the baseline contract is always honoured.
"""
import asyncio
import os
import json
import sys
import traceback

MODEL = "qwen/qwen3.5-9b"
MAX_STEPS = 5
CONCURRENT_REQUESTS = 5
DEPENDENCIES = [
    "openai", "httpx", "tenacity", "sympy", "yfinance",
    "requests", "beautifulsoup4", "lxml", "tavily-python",
]


async def run_batch(inputs: list, api_key: str) -> list:
    if not api_key:
        return ["unknown"] * len(inputs)

    # Inject API key into env so all sub-modules can read it.
    os.environ["IRONLABS_API_KEY"] = api_key

    try:
        from agent.orchestrator import answer_batch
        return await answer_batch(inputs)
    except Exception as e:
        sys.stderr.write(f"[agent.py] orchestrator failed: {e}\n")
        traceback.print_exc(file=sys.stderr)
        # Fallback to baseline single-shot so we never crash.
        return await _baseline_fallback(inputs, api_key)


async def _baseline_fallback(inputs, api_key):
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=api_key, base_url="https://chat.ironlabs.ai/api/v1/slm/completions")
    sem = asyncio.Semaphore(CONCURRENT_REQUESTS)
    sysprompt = (
        "You are a senior equity research analyst. Answer comprehensively. "
        "Include exact numbers with units ($M, %, x, bps). Show calculations. "
        "For comparisons, state ranks explicitly. Answer every sub-part of the question."
    )

    async def _call(inp):
        async with sem:
            r = await client.chat.completions.create(
                model=MODEL, temperature=0,
                messages=[{"role": "system", "content": sysprompt},
                          {"role": "user", "content": inp}],
            )
            return (r.choices[0].message.content or "").strip()

    return list(await asyncio.gather(*(_call(i) for i in inputs)))


if __name__ == "__main__":
    inputs_file = sys.argv[1]
    with open(inputs_file) as f:
        inputs = json.load(f)
    api_key = os.environ.get("IRONLABS_API_KEY") or os.environ.get("IronLabs_API_KEY", "")
    predictions = asyncio.run(run_batch(inputs, api_key))
    print(json.dumps(predictions))
