"""The brain. Routes each question through the pipeline configured in config.

Modes:
  single_shot    — one improved LLM call (good fallback / fast).
  multi_step     — planner -> researcher -> calculator -> synthesizer (+critic).
  multi_step_tools — same as multi_step but USE_TOOLS=True (default).

Both `answer_question` (one) and `answer_batch` (many, concurrent) are exposed.
"""
import asyncio
import sys
import traceback

from agent import config
from agent.llm.ironlabs_client import call_llm
from agent.prompts.versions import get as get_prompt
from agent.agents import (
    planner_agent, researcher_agent, calculator_agent,
    synthesizer_agent, critic_agent,
)


async def _single_shot(question: str) -> str:
    system = get_prompt(config.PROMPT_VERSION, "single_shot")
    return await call_llm(system, question, temperature=0, stage="single_shot", max_tokens=1800)


async def _multi_step(question: str) -> str:
    try:
        plan = await planner_agent.run(question)
    except Exception as e:
        sys.stderr.write(f"[planner] error: {e}\n")
        plan = {"category": "other", "entities": [], "metrics_needed": [],
                "dates_needed": [], "sub_questions": [question], "tools_needed": []}

    try:
        facts = await researcher_agent.run(question, plan)
    except Exception as e:
        sys.stderr.write(f"[researcher] error: {e}\n")
        facts = {"facts": [], "missing": []}

    try:
        calcs = await calculator_agent.run(question, plan, facts)
    except Exception as e:
        sys.stderr.write(f"[calculator] error: {e}\n")
        calcs = {"calculations": []}

    try:
        draft = await synthesizer_agent.run(question, plan, facts, calcs)
    except Exception as e:
        sys.stderr.write(f"[synth] error: {e}\n")
        draft = await _single_shot(question)

    if config.USE_CRITIC:
        try:
            audit = await critic_agent.run(question, draft)
            if audit.get("needs_revision") and audit.get("issues"):
                draft = await synthesizer_agent.run(
                    question, plan, facts, calcs, feedback=audit.get("issues", [])
                )
        except Exception as e:
            sys.stderr.write(f"[critic] error: {e}\n")

    return draft


async def answer_question(question: str) -> str:
    try:
        if config.ORCHESTRATION_MODE == "single_shot":
            return await _single_shot(question)
        return await _multi_step(question)
    except Exception as e:
        sys.stderr.write(f"[orchestrator] hard failure: {e}\n")
        traceback.print_exc(file=sys.stderr)
        try:
            return await _single_shot(question)
        except Exception:
            return "unknown"


async def answer_batch(questions):
    return list(await asyncio.gather(*(answer_question(q) for q in questions)))
