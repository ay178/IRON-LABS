"""Self-consistency: run a stage N times and merge / vote.

For numeric-heavy answers we ask the LLM to merge runs, preserving every
unique number that appears in a majority of runs.
"""
import asyncio
import re
from collections import Counter

from agent.llm.ironlabs_client import call_llm
from agent import config


async def with_self_consistency(stage_fn, n: int = None, **kwargs) -> str:
    n = n or config.SELF_CONSISTENCY_N
    if n <= 1:
        return await stage_fn(**kwargs)

    samples = await asyncio.gather(*(stage_fn(**kwargs) for _ in range(n)))
    # Quick numeric vote: extract numbers from each, keep most common.
    if all(isinstance(s, str) for s in samples):
        # Ask the LLM to merge them, preferring numbers that appear consistently.
        merger_prompt = (
            "You are a precision merger. Given N candidate answers to the same financial "
            "question, produce ONE final answer that keeps every numeric figure that\n"
            "appears in a MAJORITY of candidates, includes ALL units ($, %, M, B, x, bps),\n"
            "and lists every requested sub-part of the question. Discard contradictions."
        )
        joined = "\n\n---\n\n".join(f"Candidate {i+1}:\n{s}" for i, s in enumerate(samples))
        return await call_llm(merger_prompt, joined, temperature=0, stage="merge")
    return samples[0]


def extract_numbers(text: str):
    return re.findall(r"[-+]?[\d,]+\.?\d*\s*(?:%|x\b|million|billion|thousand|bps)?", text or "")
