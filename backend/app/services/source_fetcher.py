"""Fetches remote source code for analysis-by-URL requests.

Used when `AnalysisRequest.url` is set instead of inline `code`. URL safety
(scheme + SSRF target checks) is delegated to `services.url_safety`, which is
shared with the Lighthouse audit service.
"""

import logging

import httpx

from services.url_safety import UnsafeUrlError, ensure_safe_http_url

logger = logging.getLogger(__name__)

_MAX_SOURCE_BYTES = 200_000
_FETCH_TIMEOUT_SECONDS = 10.0


class SourceFetchError(Exception):
    """Raised when a submitted URL cannot be safely fetched."""


def fetch_source(url: str) -> str:
    try:
        ensure_safe_http_url(url)
    except UnsafeUrlError as exc:
        raise SourceFetchError(str(exc)) from exc

    try:
        response = httpx.get(
            url,
            timeout=_FETCH_TIMEOUT_SECONDS,
            follow_redirects=False,
            headers={"User-Agent": "ai-performance-engineer/0.1"},
        )
    except httpx.HTTPError as exc:
        raise SourceFetchError(f"Failed to fetch URL: {exc}") from exc

    if response.is_redirect:
        raise SourceFetchError("URL redirects are not allowed")
    if response.status_code != 200:
        raise SourceFetchError(f"URL returned HTTP {response.status_code}")

    content = response.content
    if len(content) > _MAX_SOURCE_BYTES:
        raise SourceFetchError(f"Source exceeds the {_MAX_SOURCE_BYTES}-byte limit")

    logger.info("Fetched %d bytes of source from %s", len(content), url)
    return content.decode("utf-8", errors="replace")
