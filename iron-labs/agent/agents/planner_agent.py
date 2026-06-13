"""Planner: classifies the question and produces a JSON execution plan."""
import json
import re

from agent.llm.ironlabs_client import call_llm
from agent.prompts.versions import get as get_prompt
from agent import config


def _parse_json(s: str) -> dict:
    s = s.strip()
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if m:
        s = m.group(0)
    try:
        return json.loads(s)
    except Exception:
        return {}


async def run(question: str) -> dict:
    system = get_prompt(config.PROMPT_VERSION, "planner")
    out = await call_llm(system, question, temperature=0, stage="planner")
    plan = _parse_json(out)
    # Safe defaults
    plan.setdefault("category", "other")
    plan.setdefault("entities", [])
    plan.setdefault("metrics_needed", [])
    plan.setdefault("dates_needed", [])
    plan.setdefault("sub_questions", [question])
    plan.setdefault("tools_needed", [])
    plan.setdefault("expected_output_format", "")
    plan["_raw"] = out
    return plan
