"""Profiler node: identifies performance bottlenecks in submitted code."""

import logging

from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import PerformanceAnalysisState
from services.llm import get_llm
from services.prompts import PROFILER_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def profile_code(state: PerformanceAnalysisState) -> PerformanceAnalysisState:
    llm = get_llm()
    user_prompt = (
        f"Language: {state.get('language', 'unknown')}\n"
        f"Goal: {state.get('goal') or 'general performance review'}\n\n"
        f"Code:\n```\n{state['code']}\n```"
    )

    logger.info("Profiling code (%d chars)", len(state["code"]))
    response = llm.invoke(
        [SystemMessage(content=PROFILER_SYSTEM_PROMPT), HumanMessage(content=user_prompt)]
    )
    bottlenecks = [
        line.strip("- ").strip() for line in str(response.content).splitlines() if line.strip()
    ]

    return {"bottlenecks": bottlenecks}
