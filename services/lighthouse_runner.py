"""Runs a Lighthouse audit by shelling out to the Node.js `lighthouse`
package (no Python equivalent exists). Kept in `services/` so it stays
usable outside the FastAPI app, same as `source_fetcher.py`.
"""

import json
import logging
import subprocess
from pathlib import Path

from services.url_safety import ensure_safe_http_url

logger = logging.getLogger(__name__)

_RUNNER_SCRIPT = Path(__file__).parent / "lighthouse" / "run-lighthouse.mjs"
_TIMEOUT_SECONDS = 90


class LighthouseError(Exception):
    """Raised when a Lighthouse audit cannot be completed."""


def run_lighthouse_audit(url: str) -> dict:
    """Run a Lighthouse audit against `url` and return the parsed JSON payload.

    Raises `services.url_safety.UnsafeUrlError` if the URL fails the shared
    SSRF guard, or `LighthouseError` for any failure in the Node subprocess
    itself (missing Node.js, timeout, non-zero exit, malformed output).
    """
    ensure_safe_http_url(url)

    logger.info("Running Lighthouse audit for %s", url)
    try:
        process = subprocess.run(
            ["node", str(_RUNNER_SCRIPT), url],
            capture_output=True,
            text=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except FileNotFoundError as exc:
        raise LighthouseError(
            "Node.js executable not found. Install Node.js and run `npm install` "
            "in services/lighthouse."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise LighthouseError(f"Lighthouse audit timed out after {_TIMEOUT_SECONDS}s") from exc

    if process.returncode != 0:
        raise LighthouseError(f"Lighthouse audit failed: {_extract_error(process.stderr)}")

    try:
        payload = json.loads(process.stdout)
    except json.JSONDecodeError as exc:
        raise LighthouseError("Lighthouse returned malformed output") from exc

    if process.stderr.strip():
        # The runner exits 0 even when a non-fatal step (e.g. Chrome temp
        # profile cleanup on Windows) fails after the audit itself
        # succeeded — surface that as a warning rather than dropping it.
        logger.warning(
            "Lighthouse audit for %s completed with warnings: %s", url, process.stderr.strip()
        )

    logger.info("Lighthouse audit complete for %s", url)
    return payload


def _extract_error(stderr: str) -> str:
    try:
        detail = json.loads(stderr).get("error")
        if detail:
            return detail
    except (json.JSONDecodeError, AttributeError):
        pass
    return stderr.strip() or "unknown error"
