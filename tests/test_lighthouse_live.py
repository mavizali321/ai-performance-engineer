"""Live Lighthouse integration test.

Requires Node.js and the dependencies in services/lighthouse/package.json
(`npm install` inside that directory), plus a Chrome/Chromium installation
that chrome-launcher can find. Launches a real headless browser and hits a
real network address, so it is excluded from the default `pytest` run (see
pytest.ini) and must be run explicitly:

    pytest -m integration tests/test_lighthouse_live.py -v
"""

import pytest

from services.lighthouse_runner import run_lighthouse_audit

pytestmark = pytest.mark.integration


def test_lighthouse_against_example_com() -> None:
    result = run_lighthouse_audit("https://example.com")
    scores = result["scores"]

    assert scores["performance"] is not None
    assert 0.0 <= scores["performance"] <= 1.0

    assert scores["accessibility"] is not None
    assert 0.0 <= scores["accessibility"] <= 1.0

    assert scores["seo"] is not None
    assert 0.0 <= scores["seo"] <= 1.0
