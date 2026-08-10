import json

import pytest

from agents.nodes import lighthouse_analyzer
from agents.nodes.lighthouse_analyzer import LighthouseAnalysisError, analyze_lighthouse_report


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


class _FakeLLM:
    def __init__(self, content: str) -> None:
        self._content = content

    def invoke(self, _messages):
        return _FakeMessage(self._content)


_SAMPLE_ISSUE = {
    "title": "Render-blocking resources",
    "category": "Performance",
    "severity": "high",
    "estimated_improvement": "+15 points to Performance if fixed",
    "recommendation": "Defer non-critical CSS/JS.",
}


def test_returns_parsed_issues(monkeypatch) -> None:
    monkeypatch.setattr(lighthouse_analyzer, "get_llm", lambda: _FakeLLM(json.dumps([_SAMPLE_ISSUE])))

    result = analyze_lighthouse_report({"url": "https://example.com", "scores": {}, "audits": []})

    assert result["issues"] == [_SAMPLE_ISSUE]


def test_strips_markdown_code_fences(monkeypatch) -> None:
    fenced = "```json\n" + json.dumps([_SAMPLE_ISSUE]) + "\n```"
    monkeypatch.setattr(lighthouse_analyzer, "get_llm", lambda: _FakeLLM(fenced))

    result = analyze_lighthouse_report({"url": "https://example.com", "scores": {}, "audits": []})

    assert result["issues"] == [_SAMPLE_ISSUE]


def test_raises_on_non_json_response(monkeypatch) -> None:
    monkeypatch.setattr(lighthouse_analyzer, "get_llm", lambda: _FakeLLM("not json"))

    with pytest.raises(LighthouseAnalysisError):
        analyze_lighthouse_report({"url": "https://example.com", "scores": {}, "audits": []})


def test_raises_when_response_is_not_a_list(monkeypatch) -> None:
    monkeypatch.setattr(lighthouse_analyzer, "get_llm", lambda: _FakeLLM(json.dumps({"a": 1})))

    with pytest.raises(LighthouseAnalysisError):
        analyze_lighthouse_report({"url": "https://example.com", "scores": {}, "audits": []})
