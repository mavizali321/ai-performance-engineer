import pytest

from services.url_safety import UnsafeUrlError, ensure_safe_http_url


def test_allows_public_https_url() -> None:
    assert ensure_safe_http_url("https://example.com/path") == "https://example.com/path"


def test_rejects_non_http_scheme() -> None:
    with pytest.raises(UnsafeUrlError):
        ensure_safe_http_url("ftp://example.com/file")


def test_rejects_loopback_host() -> None:
    with pytest.raises(UnsafeUrlError):
        ensure_safe_http_url("http://127.0.0.1/")


def test_rejects_blocked_hostname() -> None:
    with pytest.raises(UnsafeUrlError):
        ensure_safe_http_url("http://localhost/")


def test_rejects_link_local_host() -> None:
    """Covers the cloud metadata endpoint SSRF target (169.254.169.254)."""
    with pytest.raises(UnsafeUrlError):
        ensure_safe_http_url("http://169.254.169.254/latest/meta-data/")
