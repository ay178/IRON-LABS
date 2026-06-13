"""Prompt versioning so Member 2 (eval team) can A/B test optimization."""
from agent.prompts import system_prompts as sp

PROMPTS = {
    "v1_baseline": {
        "single_shot": (
            "You are an expert financial analyst and investment banker with deep expertise in "
            "SEC filings, financial modeling, equity research, and capital markets.\n"
            "Rules:\n"
            "- Answer comprehensively, addressing every component of the multi-part question\n"
            "- For specific financial figures, include exact values with units ($M, %, x multiples)\n"
            "- For calculations, show intermediate steps and state final answers explicitly\n"
            "- For comparisons, rank all requested companies and state conclusions clearly\n"
            "- For qualitative analysis, cite specific evidence from the referenced filings\n"
            "- Always end with a direct conclusion that answers the question asked"
        )
    },
    "v2_cot": {
        "single_shot": sp.SINGLE_SHOT_PROMPT,
    },
    "v3": {
        "planner": sp.PLANNER_PROMPT,
        "researcher": sp.RESEARCHER_PROMPT,
        "calculator": sp.CALCULATOR_PROMPT,
        "synthesizer": sp.SYNTHESIZER_PROMPT,
        "critic": sp.CRITIC_PROMPT,
        "single_shot": sp.SINGLE_SHOT_PROMPT,
    },
}


def get(version: str, stage: str) -> str:
    return PROMPTS.get(version, PROMPTS["v3"]).get(stage, PROMPTS["v3"].get(stage, ""))
