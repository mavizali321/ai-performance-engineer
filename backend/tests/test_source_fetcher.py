import pytest

from backend.app.services.source_fetcher import SourceFetchError, fetch_source


def test_rejects_non_http_scheme() -> None:
    with pytest.raises(SourceFetchError):
        fetch_source("ftp://example.com/file.py")


def test_rejects_loopback_host() -> None:
    with pytest.raises(SourceFetchError):
        fetch_source("http://127.0.0.1/file.py")


def test_rejects_blocked_hostname() -> None:
    with pytest.raises(SourceFetchError):
        fetch_source("http://localhost/file.py")


def test_rejects_link_local_host() -> None:
    """Covers the cloud metadata endpoint SSRF target (169.254.169.254)."""
    with pytest.raises(SourceFetchError):
        fetch_source("http://169.254.169.254/latest/meta-data/")
