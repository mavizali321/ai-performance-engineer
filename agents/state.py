"""Shared state schema for the performance analysis graph."""

from typing import TypedDict


class PerformanceAnalysisState(TypedDict, total=False):
    code: str
    language: str
    goal: str
    bottlenecks: list[str]
    recommendations: list[str]


class LighthouseAnalysisState(TypedDict, total=False):
    url: str
    scores: dict[str, float | None]
    audits: list[dict]
    issues: list[dict]
