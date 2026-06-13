"""Synthesizer: produces the final answer string for submission.json.

Receives the question, plan, facts, calcs, and (optionally) critic feedback.
Must write a thorough, eval-rubric-friendly answer (numbers + units + ranks + conclusion).
"""
import json

from agent.llm.ironlabs_client import call_llm
from agent.prompts.versions import get as get_prompt
from agent.prompts.few_shot_bank import format_few_shots
from agent.prompts.output_formats import get_format
from agent import config


async def run(question: str, plan: dict, facts: dict, calcs: dict, feedback: list = None) -> str:
    system = get_prompt(config.PROMPT_VERSION, "synthesizer")
    category = plan.get("category", "other")
    fmt = get_format(category)
    fs = format_few_shots(category, k=1)

    user_parts = [f"QUESTION:\n{question}\n"]
    if fs:
        user_parts.append(fs)
    user_parts.append(fmt)
    user_parts.append("PLAN:\n" + json.dumps(plan, indent=2)[:1200])
    user_parts.append("FACTS (use these numbers verbatim):\n" + json.dumps(facts.get("facts", []), indent=2)[:3500])
    user_parts.append("CALCULATIONS (use these results verbatim):\n" + json.dumps(calcs.get("calculations", []), indent=2)[:2500])
    if feedback:
        user_parts.append(
            "CRITIC FEEDBACK \u2014 you MUST address every issue below in your revised answer:\n"
            + "\n".join(f"  - {f}" for f in feedback)
        )
    user_parts.append(
        "Now write the FINAL ANSWER. Be thorough. Include every number with units, "
        "every ranking, every sub-part of the question, and end with 'Conclusion:'."
    )
    user = "\n\n".join(user_parts)

    out = await call_llm(system, user, temperature=0.0, stage="synthesizer", max_tokens=1800)
    return out
