"""SSRF protection for user-submitted profile URLs."""

import ipaddress
import socket
from urllib.parse import urlparse


class SSRFError(Exception):
    """Raised when a URL fails SSRF safety validation."""


def _is_forbidden_ip(ip_str: str) -> bool:
    """Return True if an IP address is private, loopback, link-local, or reserved."""
    ip = ipaddress.ip_address(ip_str)
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_profile_url(
    url: str,
    *,
    allowed_hosts: set[str] | None = None,
    resolve_dns: bool = True,
) -> str:
    """Validate a user-submitted profile URL against SSRF rules.

    - Only http/https schemes allowed.
    - Hostname must be present and match `allowed_hosts` when provided.
    - Blocks literal private/loopback/link-local IPs and DNS-resolved private IPs.
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise SSRFError("Only http and https URLs are permitted.")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise SSRFError("URL must include a valid hostname.")

    if hostname in {"localhost", "127.0.0.1", "::1", "0.0.0.0"}:
        raise SSRFError("Localhost URLs are not permitted.")

    if allowed_hosts is not None:
        normalized_allowed = {h.lower() for h in allowed_hosts}
        if hostname not in normalized_allowed and not any(
            hostname.endswith(f".{h}") for h in normalized_allowed
        ):
            raise SSRFError(f"Host '{hostname}' is not in the platform allow-list.")

    # Check if hostname is a literal IP
    try:
        if _is_forbidden_ip(hostname):
            raise SSRFError("Private or reserved IP addresses are not permitted.")
        return parsed.geturl()
    except ValueError:
        pass

    if resolve_dns:
        try:
            addr_info = socket.getaddrinfo(hostname, None)
        except socket.gaierror as exc:
            raise SSRFError(f"Unable to resolve host '{hostname}'.") from exc

        for entry in addr_info:
            ip_str = str(entry[4][0])
            if _is_forbidden_ip(ip_str):
                raise SSRFError(
                    f"Host '{hostname}' resolves to a forbidden IP address."
                )

    return parsed.geturl()
