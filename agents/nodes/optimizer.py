"""Optimizer node: turns identified bottlenecks into actionable recommendations."""

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import PerformanceAnalysisState
from services.llm import get_llm
from services.prompts import OPTIMIZER_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def optimize_code(state: PerformanceAnalysisState) -> PerformanceAnalysisState:
    llm = get_llm()
    bottlenecks = state.get("bottlenecks", [])
    user_prompt = (
        f"Language: {state.get('language', 'unknown')}\n"
        f"Goal: {state.get('goal') or 'general performance review'}\n\n"
        f"Code:\n```\n{state['code']}\n```\n\n"
        "Bottlenecks:\n" + "\n".join(f"- {b}" for b in bottlenecks)
    )

    logger.info("Generating optimizations for %d bottlenecks", len(bottlenecks))
    response = llm.invoke(
        [SystemMessage(content=OPTIMIZER_SYSTEM_PROMPT), HumanMessage(content=user_prompt)]
    )
    recommendations = [
        line.strip("- ").strip() for line in str(response.content).splitlines() if line.strip()
    ]

    return {"recommendations": recommendations}
