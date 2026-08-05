"""Shared SSRF guard for any service that makes an outbound HTTP(S) request
against a user-supplied URL (source-by-URL fetching, Lighthouse audits, ...).
"""

import ipaddress
import socket
from urllib.parse import urlparse

_BLOCKED_HOSTNAMES = {"localhost", "metadata.google.internal"}


class UnsafeUrlError(Exception):
    """Raised when a URL is not safe for the backend to request on a user's behalf."""


def ensure_safe_http_url(url: str) -> str:
    """Validate that `url` is a public http(s) URL and return it unchanged."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise UnsafeUrlError(f"Unsupported URL scheme: {parsed.scheme!r}")
    if not parsed.hostname:
        raise UnsafeUrlError("URL is missing a hostname")

    hostname = parsed.hostname
    if hostname.lower() in _BLOCKED_HOSTNAMES:
        raise UnsafeUrlError(f"Host {hostname!r} is not allowed")

    try:
        candidates = socket.getaddrinfo(hostname, None)
    except socket.gaierror as exc:
        raise UnsafeUrlError(f"Could not resolve host {hostname!r}") from exc

    for _family, _type, _proto, _canonname, sockaddr in candidates:
        ip = ipaddress.ip_address(sockaddr[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise UnsafeUrlError(f"Host {hostname!r} resolves to a non-public address")

    return url
