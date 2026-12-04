"""Target safety, scope validation, and SSRF protection gate."""
import ipaddress
import socket
from typing import List, Optional, Tuple
from urllib.parse import urlparse

from app.core.errors import ErrorCode, UWTPException


def validate_target_url(
    url: str,
    allowed_domains: Optional[List[str]] = None,
    authorized: bool = True,
    allow_private_targets: bool = False,
) -> Tuple[str, str]:
    """Validate URL scheme, authorization, domain scope, and SSRF IP safety.

    Returns (normalized_url, hostname).
    Raises UWTPException(ERR-010) on unsafe or out-of-scope targets.
    """
    if not authorized:
        raise UWTPException(
            error_code=ErrorCode.ERR_010,
            message="Target scan requires explicit owner/tester authorization confirmation.",
            status_code=403,
            retryable=False,
        )

    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise UWTPException(
            error_code=ErrorCode.ERR_010,
            message="Invalid target URL. Only http:// and https:// URLs with a valid hostname are permitted.",
            status_code=400,
            retryable=False,
        )

    hostname = parsed.hostname.lower()

    # Check domain allowlist if provided
    if allowed_domains:
        normalized_allowed = [d.lower().strip() for d in allowed_domains if d.strip()]
        if normalized_allowed and not any(
            hostname == d or hostname.endswith(f".{d}") for d in normalized_allowed
        ):
            raise UWTPException(
                error_code=ErrorCode.ERR_010,
                message=f"Target hostname '{hostname}' is outside configured allowed_domains scope.",
                status_code=403,
                retryable=False,
            )

    # SSRF / Private IP protection
    if not allow_private_targets:
        if hostname in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
            raise UWTPException(
                error_code=ErrorCode.ERR_010,
                message="Localhost and loopback targets are blocked by default SSRF policy.",
                status_code=403,
                retryable=False,
            )
        try:
            addr_info = socket.getaddrinfo(hostname, None)
            for item in addr_info:
                ip_str = item[4][0]
                ip_obj = ipaddress.ip_address(ip_str)
                if (
                    ip_obj.is_private
                    or ip_obj.is_loopback
                    or ip_obj.is_link_local
                    or ip_obj.is_multicast
                    or ip_obj.is_reserved
                    or ip_obj.is_unspecified
                ):
                    raise UWTPException(
                        error_code=ErrorCode.ERR_010,
                        message=f"Target resolves to restricted IP range ({ip_str}). Blocked by SSRF policy.",
                        status_code=403,
                        retryable=False,
                    )
        except UWTPException:
            raise
        except socket.gaierror:
            raise UWTPException(
                error_code=ErrorCode.ERR_004,
                message=f"DNS resolution failed for hostname '{hostname}'.",
                status_code=400,
                retryable=True,
            )

    return parsed.geturl(), hostname
