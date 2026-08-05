import pytest
from pydantic import ValidationError

from backend.app.schemas.analysis import AnalysisRequest


def test_rejects_neither_code_nor_url() -> None:
    with pytest.raises(ValidationError):
        AnalysisRequest(language="python")


def test_rejects_both_code_and_url() -> None:
    with pytest.raises(ValidationError):
        AnalysisRequest(language="python", code="print(1)", url="https://example.com/a.py")


def test_accepts_inline_code() -> None:
    request = AnalysisRequest(language="python", code="print(1)")
    assert request.code == "print(1)"
    assert request.url is None


def test_accepts_url() -> None:
    request = AnalysisRequest(language="python", url="https://example.com/a.py")
    assert request.url == "https://example.com/a.py"
    assert request.code is None
