"""Calculator agent: LLM proposes formulas, python tool evaluates them.

This prevents the most common failure mode (LLM arithmetic errors).
"""
import json
import re

from agent.llm.ironlabs_client import call_llm
from agent.prompts.versions import get as get_prompt
from agent.tools import calculator as calc_tool
from agent import config


def _safe_json(s: str) -> dict:
    s = s.strip()
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if m:
        s = m.group(0)
    try:
        return json.loads(s)
    except Exception:
        return {"calculations": [], "_raw": s}


async def run(question: str, plan: dict, facts: dict) -> dict:
    system = get_prompt(config.PROMPT_VERSION, "calculator")
    user = (
        f"QUESTION:\n{question}\n\n"
        f"PLAN:\n{json.dumps(plan, indent=2)[:1500]}\n\n"
        f"FACTS:\n{json.dumps(facts.get('facts', []), indent=2)[:4000]}\n\n"
        "List every calculation needed. For each include 'formula' as a plain math "
        "expression in python syntax (e.g. '(2865507/1905871)**(1/2)-1') so it can "
        "be re-evaluated for correctness."
    )
    raw = await call_llm(system, user, temperature=0, stage="calculator")
    parsed = _safe_json(raw)

    # Re-evaluate every formula via the safe calculator tool.
    verified = []
    for c in parsed.get("calculations", []) or []:
        formula = c.get("formula", "")
        try:
            val = calc_tool.evaluate(formula) if formula else None
            c["verified_result"] = val
        except Exception as e:
            c["verified_result"] = None
            c["calc_error"] = str(e)
        verified.append(c)
    parsed["calculations"] = verified
    parsed["_raw"] = raw
    return parsed
