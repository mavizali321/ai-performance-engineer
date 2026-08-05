import json
import logging
import subprocess

import pytest

from services.lighthouse_runner import LighthouseError, run_lighthouse_audit
from services.url_safety import UnsafeUrlError


def test_rejects_unsafe_url() -> None:
    with pytest.raises(UnsafeUrlError):
        run_lighthouse_audit("http://127.0.0.1/")


def test_returns_parsed_payload_on_success(monkeypatch) -> None:
    payload = {"url": "https://example.com/", "scores": {"performance": 0.9}}

    def fake_run(*_args, **_kwargs):
        return subprocess.CompletedProcess(
            args=["node"], returncode=0, stdout=json.dumps(payload), stderr=""
        )

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert run_lighthouse_audit("https://example.com") == payload


def test_raises_on_nonzero_exit(monkeypatch) -> None:
    def fake_run(*_args, **_kwargs):
        return subprocess.CompletedProcess(
            args=["node"], returncode=1, stdout="", stderr=json.dumps({"error": "boom"})
        )

    monkeypatch.setattr(subprocess, "run", fake_run)

    with pytest.raises(LighthouseError, match="boom"):
        run_lighthouse_audit("https://example.com")


def test_raises_on_timeout(monkeypatch) -> None:
    def fake_run(*_args, **_kwargs):
        raise subprocess.TimeoutExpired(cmd="node", timeout=90)

    monkeypatch.setattr(subprocess, "run", fake_run)

    with pytest.raises(LighthouseError, match="timed out"):
        run_lighthouse_audit("https://example.com")


def test_raises_when_node_missing(monkeypatch) -> None:
    def fake_run(*_args, **_kwargs):
        raise FileNotFoundError("node")

    monkeypatch.setattr(subprocess, "run", fake_run)

    with pytest.raises(LighthouseError, match="Node.js"):
        run_lighthouse_audit("https://example.com")


def test_success_survives_nonfatal_cleanup_warning_on_stderr(monkeypatch, caplog) -> None:
    """Regression test: a Chrome temp-profile cleanup EPERM (Windows) prints a
    warning to stderr but the runner still exits 0 — this must return the
    scores, not raise, and the warning should still reach the logs."""
    payload = {"url": "https://example.com/", "scores": {"performance": 0.9}}

    def fake_run(*_args, **_kwargs):
        return subprocess.CompletedProcess(
            args=["node"],
            returncode=0,
            stdout=json.dumps(payload),
            stderr="warning: failed to clean up Chrome temp profile: EPERM\n",
        )

    monkeypatch.setattr(subprocess, "run", fake_run)

    with caplog.at_level(logging.WARNING, logger="services.lighthouse_runner"):
        result = run_lighthouse_audit("https://example.com")

    assert result == payload
    assert any("completed with warnings" in record.message for record in caplog.records)


def test_raises_on_malformed_output(monkeypatch) -> None:
    def fake_run(*_args, **_kwargs):
        return subprocess.CompletedProcess(args=["node"], returncode=0, stdout="not json", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    with pytest.raises(LighthouseError, match="malformed"):
        run_lighthouse_audit("https://example.com")
