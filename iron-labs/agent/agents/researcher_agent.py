"""Researcher: gathers facts via tools (if enabled) and/or LLM knowledge.

Gracefully degrades when tools aren't allowed / fail — still asks the LLM to
enumerate every relevant fact it knows.
"""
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
        return {"facts": [], "missing": [], "_raw": s}


async def run(question: str, plan: dict) -> dict:
    tool_evidence = ""
    if config.USE_TOOLS:
        tool_evidence = await _gather_tool_evidence(plan)

    system = get_prompt(config.PROMPT_VERSION, "researcher")
    user = (
        f"QUESTION:\n{question}\n\n"
        f"PLAN:\n{json.dumps(plan, indent=2)[:2000]}\n\n"
        f"EVIDENCE FROM TOOLS (may be empty):\n{tool_evidence[:6000]}\n\n"
        "Enumerate every numeric fact relevant to the sub-questions. "
        "If tools returned data, prefer those numbers. If not, use your knowledge but "
        "flag uncertainty by adding the fact to 'missing'."
    )
    raw = await call_llm(system, user, temperature=0, stage="researcher")
    parsed = _safe_json(raw)
    parsed["_raw"] = raw
    parsed["_tool_evidence"] = tool_evidence[:8000]
    return parsed


async def _gather_tool_evidence(plan: dict) -> str:
    """Call the tools the planner asked for. Best-effort; failures are silent."""
    evidence_chunks = []
    tools_needed = set(plan.get("tools_needed") or [])
    entities = plan.get("entities") or []
    dates = plan.get("dates_needed") or []

    # --- Stock prices ---
    if "stock_price" in tools_needed and entities:
        try:
            from agent.tools import stock_price as sp
            for tk in entities[:5]:
                for d in dates[:5]:
                    try:
                        v = sp.get_price_on_date(tk, d)
                        if v is not None:
                            evidence_chunks.append(f"[stock_price] {tk} close on {d}: ${v:.2f}")
                    except Exception:
                        pass
        except Exception:
            pass

    # --- SEC filings ---
    if "sec_fetch" in tools_needed and entities:
        try:
            from agent.tools import sec_fetch as sec
            for tk in entities[:3]:
                try:
                    txt = sec.get_filing_summary(tk, form="10-K")
                    if txt:
                        evidence_chunks.append(f"[sec_fetch] {tk} 10-K key sections:\n{txt[:2500]}")
                except Exception:
                    pass
        except Exception:
            pass

    # --- Web search ---
    if "web_search" in tools_needed:
        try:
            from agent.tools import web_search as ws
            for sq in (plan.get("sub_questions") or [])[:3]:
                try:
                    results = await ws.search(sq, max_results=4)
                    if results:
                        snippet = "\n".join(f"- {r.get('title','')}: {r.get('content','')[:300]}" for r in results)
                        evidence_chunks.append(f"[web_search] '{sq}':\n{snippet}")
                except Exception:
                    pass
        except Exception:
            pass

    return "\n\n".join(evidence_chunks)
