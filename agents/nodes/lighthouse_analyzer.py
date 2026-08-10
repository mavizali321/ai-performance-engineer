"""Lighthouse analyzer node: turns a Lighthouse audit report into prioritized,
severity-ranked optimization recommendations with estimated score impact."""

import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import LighthouseAnalysisState
from services.llm import get_llm
from services.prompts import LIGHTHOUSE_ANALYZER_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class LighthouseAnalysisError(Exception):
    """Raised when the LLM response cannot be parsed as the expected JSON shape."""


def analyze_lighthouse_report(state: LighthouseAnalysisState) -> LighthouseAnalysisState:
    llm = get_llm()
    scores = state.get("scores", {})
    audits = state.get("audits", [])

    user_prompt = (
        f"URL: {state.get('url', 'unknown')}\n\n"
        f"Scores: {json.dumps(scores)}\n\n"
        f"Failing audits:\n{json.dumps(audits, indent=2)}"
    )

    logger.info(
        "Analyzing Lighthouse report for %s (%d failing audits)", state.get("url"), len(audits)
    )
    response = llm.invoke(
        [SystemMessage(content=LIGHTHOUSE_ANALYZER_SYSTEM_PROMPT), HumanMessage(content=user_prompt)]
    )
    issues = _parse_issues(str(response.content))

    return {"issues": issues}


def _parse_issues(content: str) -> list[dict]:
    """Parse the LLM's JSON array response, tolerating a ```json fence even
    though the prompt asks the model not to use one."""
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[len("json") :]
        text = text.strip()

    try:
        issues = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LighthouseAnalysisError(f"LLM returned non-JSON output: {exc}") from exc

    if not isinstance(issues, list):
        raise LighthouseAnalysisError("LLM response was not a JSON array")

    return issues
