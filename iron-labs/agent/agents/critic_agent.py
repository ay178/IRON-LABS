"""Critic agent: audits a draft answer; triggers one revision if needed."""
import json
import re

from agent.llm.ironlabs_client import call_llm
from agent.prompts.versions import get as get_prompt
from agent import config


def _safe_json(s: str) -> dict:
    s = s.strip()
    m = re.search(r"\{.*\}", s, flags=re.DOTALL)
    if m:
        s = m.group(0)
    try:
        return json.loads(s)
    except Exception:
        return {"needs_revision": False, "issues": [], "_raw": s}


async def run(question: str, draft: str) -> dict:
    system = get_prompt(config.PROMPT_VERSION, "critic")
    user = (
        f"ORIGINAL QUESTION:\n{question}\n\n"
        f"DRAFT ANSWER:\n{draft}\n\n"
        "Audit this draft. Return JSON only."
    )
    raw = await call_llm(system, user, temperature=0, stage="critic")
    parsed = _safe_json(raw)
    parsed.setdefault("issues", [])
    parsed.setdefault("needs_revision", False)
    return parsed
