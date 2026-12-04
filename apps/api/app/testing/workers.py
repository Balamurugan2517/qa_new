"""Modular website testing workers and tool adapters."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import re
import shutil
import socket
import ssl
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

import httpx

from app.models.finding import FindingSeverity
from app.models.test import TestDefinition, TestStatus


SENSITIVE_RE = re.compile(
    r"(?i)(authorization|cookie|set-cookie|password|secret|api[_-]?key|token)\s*[:=]\s*[^\s;,\n]+"
)


def redact_sensitive(text: Optional[str]) -> Optional[str]:
    if not text:
        return text
    return SENSITIVE_RE.sub(r"\1: [REDACTED]", text)


class _PageParser(HTMLParser):
    """Lightweight HTML5 structure, SEO, and accessibility parser."""

    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self.has_doctype = False
        self.html_lang: Optional[str] = None
        self.title: str = ""
        self._in_title = False
        self.meta_description: Optional[str] = None
        self.meta_viewport: Optional[str] = None
        self.canonical_url: Optional[str] = None
        self.links: List[str] = []
        self.images: List[Dict[str, Optional[str]]] = []
        self.forms: List[Dict[str, Any]] = []
        self.inputs: List[Dict[str, Optional[str]]] = []
        self.labels_for: set = set()
        self.headings: List[str] = []
        self.ids: List[str] = []
        self.json_ld_blocks: List[str] = []
        self._in_json_ld = False
        self._json_ld_buf: List[str] = []
        self.landmarks: List[str] = []
        self.text_len: int = 0

    def handle_decl(self, decl: str) -> None:
        if "doctype html" in decl.lower():
            self.has_doctype = True

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        attr_map = {k.lower(): v for k, v in attrs}
        t = tag.lower()
        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])

        if t == "html":
            self.html_lang = attr_map.get("lang")
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            name = (attr_map.get("name") or "").lower()
            if name == "description":
                self.meta_description = attr_map.get("content")
            elif name == "viewport":
                self.meta_viewport = attr_map.get("content")
        elif t == "link":
            rel = (attr_map.get("rel") or "").lower()
            if "canonical" in rel and attr_map.get("href"):
                self.canonical_url = attr_map["href"]
        elif t == "a" and attr_map.get("href"):
            href = attr_map["href"] or ""
            if not href.startswith(("mailto:", "tel:", "javascript:", "#")):
                self.links.append(urljoin(self.base_url, href))
        elif t == "img":
            self.images.append({
                "src": urljoin(self.base_url, attr_map["src"]) if attr_map.get("src") else None,
                "alt": attr_map.get("alt"),
            })
        elif t == "form":
            self.forms.append({
                "action": attr_map.get("action") or "",
                "method": (attr_map.get("method") or "get").lower(),
            })
        elif t in ("input", "select", "textarea"):
            if attr_map.get("type") != "hidden":
                self.inputs.append({
                    "tag": t,
                    "id": attr_map.get("id"),
                    "name": attr_map.get("name"),
                    "aria_label": attr_map.get("aria-label"),
                    "type": attr_map.get("type"),
                })
        elif t == "label" and attr_map.get("for"):
            self.labels_for.add(attr_map["for"])
        elif t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(t)
        elif t in ("main", "nav", "header", "footer"):
            self.landmarks.append(t)
        elif t == "script" and (attr_map.get("type") or "").lower() == "application/ld+json":
            self._in_json_ld = True
            self._json_ld_buf = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
        elif t == "script" and self._in_json_ld:
            self._in_json_ld = False
            self.json_ld_blocks.append("".join(self._json_ld_buf))

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data.strip()
        if self._in_json_ld:
            self._json_ld_buf.append(data)
        self.text_len += len(data.strip())


@dataclass
class SiteSnapshot:
    """Shared discovery snapshot for a target URL to avoid redundant network hits."""
    target_url: str
    hostname: str
    scheme: str
    status_code: Optional[int] = None
    final_url: Optional[str] = None
    redirect_chain: List[str] = field(default_factory=list)
    response_time_ms: float = 0.0
    headers: Dict[str, str] = field(default_factory=dict)
    cookies_meta: List[Dict[str, Any]] = field(default_factory=list)
    html: str = ""
    parsed: Optional[_PageParser] = None
    robots_status: Optional[int] = None
    robots_text: str = ""
    sitemap_status: Optional[int] = None
    sitemap_valid_xml: bool = False
    broken_links: List[Dict[str, Any]] = field(default_factory=list)
    checked_links_count: int = 0
    broken_images: List[str] = field(default_factory=list)
    not_found_status: Optional[int] = None
    tls_info: Dict[str, Any] = field(default_factory=dict)
    dns_ips: List[str] = field(default_factory=list)
    fetch_error: Optional[str] = None


def collect_site_snapshot(target_url: str, timeout: float = 12.0) -> SiteSnapshot:
    """Fetch primary page, robots.txt, sitemap.xml, TLS cert, DNS, and sample links."""
    parsed_url = urlparse(target_url)
    hostname = parsed_url.hostname or ""
    snap = SiteSnapshot(target_url=target_url, hostname=hostname, scheme=parsed_url.scheme)

    # DNS lookup
    try:
        infos = socket.getaddrinfo(hostname, None)
        snap.dns_ips = sorted({info[4][0] for info in infos})
    except Exception as exc:
        snap.tls_info["dns_error"] = str(exc)

    # TLS certificate check
    if parsed_url.scheme == "https":
        try:
            port = parsed_url.port or 443
            ctx = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=5.0) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    snap.tls_info["protocol"] = ssock.version()
                    snap.tls_info["cipher"] = ssock.cipher()[0] if ssock.cipher() else None
                    if cert:
                        not_after = cert.get("notAfter")
                        snap.tls_info["not_after"] = not_after
                        issuer = dict(x[0] for x in cert.get("issuer", []))
                        snap.tls_info["issuer"] = issuer.get("organizationName") or issuer.get("commonName")
                        if not_after:
                            exp_dt = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                            days_left = (exp_dt - datetime.now(timezone.utc)).days
                            snap.tls_info["days_until_expiry"] = days_left
        except Exception as exc:
            snap.tls_info["error"] = str(exc)

    headers_ua = {"User-Agent": "UWTP-Scanner/1.0 (+https://uwtp.local)"}
    try:
        with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers_ua) as client:
            t0 = time.perf_counter()
            resp = client.get(target_url)
            snap.response_time_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            snap.status_code = resp.status_code
            snap.final_url = str(resp.url)
            snap.redirect_chain = [str(r.url) for r in resp.history]
            snap.headers = {k.lower(): v for k, v in resp.headers.items()}
            for c in resp.cookies.jar:
                snap.cookies_meta.append({
                    "name": c.name,
                    "secure": c.secure,
                    "httponly": "httponly" in [k.lower() for k in c._rest.keys()],
                })
            snap.html = resp.text[:250000]
            parser = _PageParser(snap.final_url)
            parser.feed(snap.html)
            snap.parsed = parser

            base_origin = f"{parsed_url.scheme}://{parsed_url.netloc}"

            # robots.txt
            try:
                r_rob = client.get(f"{base_origin}/robots.txt", timeout=5.0)
                snap.robots_status = r_rob.status_code
                snap.robots_text = r_rob.text[:5000] if r_rob.status_code == 200 else ""
            except Exception:
                snap.robots_status = None

            # sitemap.xml
            try:
                r_map = client.get(f"{base_origin}/sitemap.xml", timeout=5.0)
                snap.sitemap_status = r_map.status_code
                snap.sitemap_valid_xml = (
                    r_map.status_code == 200 and ("<urlset" in r_map.text or "<sitemapindex" in r_map.text)
                )
            except Exception:
                snap.sitemap_status = None

            # 404 handling probe
            try:
                r_404 = client.get(f"{base_origin}/uwtp-nonexistent-probe-404", timeout=5.0)
                snap.not_found_status = r_404.status_code
            except Exception:
                snap.not_found_status = None

            # Bounded link check (up to 10 unique links)
            unique_links = list(dict.fromkeys(parser.links))[:10]
            for link in unique_links:
                snap.checked_links_count += 1
                try:
                    lr = client.head(link, timeout=5.0)
                    if lr.status_code == 405:
                        lr = client.get(link, timeout=5.0)
                    if lr.status_code >= 400:
                        snap.broken_links.append({"url": link, "status": lr.status_code})
                except Exception as exc:
                    snap.broken_links.append({"url": link, "error": str(exc)})

            # Bounded image availability check (up to 8 images)
            img_urls = [img["src"] for img in parser.images if img.get("src")][:8]
            for img_u in img_urls:
                try:
                    ir = client.head(img_u, timeout=5.0)
                    if ir.status_code >= 400:
                        snap.broken_images.append(f"{img_u} (HTTP {ir.status_code})")
                except Exception:
                    snap.broken_images.append(f"{img_u} (request failed)")

    except Exception as exc:
        snap.fetch_error = str(exc)

    return snap


@dataclass
class ExecutionResult:
    status: TestStatus
    passed: Optional[bool]
    score: Optional[int]
    tool_version: str
    worker_id: str
    duration_seconds: int
    output_data: Dict[str, Any]
    error_message: Optional[str] = None
    findings: List[Dict[str, Any]] = field(default_factory=list)


def _check_cli_available(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def execute_test_definition(
    td: TestDefinition,
    snap: SiteSnapshot,
    approved: bool = False,
    has_credentials: bool = False,
    has_repo_access: bool = False,
) -> ExecutionResult:
    """Run a single TestDefinition against SiteSnapshot using the appropriate adapter."""
    t0 = time.perf_counter()
    meta = td.safety_constraints or {}
    access_mode = meta.get("access_mode", "public_url")
    requires_approval = bool(meta.get("requires_approval", False))
    adapter = td.adapter_type or "http_check"

    def _finish(
        status: TestStatus,
        passed: Optional[bool],
        score: Optional[int],
        output_data: Dict[str, Any],
        tool_version: str,
        error_message: Optional[str] = None,
        findings: Optional[List[Dict[str, Any]]] = None,
    ) -> ExecutionResult:
        dur = max(1, int(round(time.perf_counter() - t0)))
        return ExecutionResult(
            status=status,
            passed=passed,
            score=score,
            tool_version=tool_version,
            worker_id=f"uwtp-{adapter}-worker",
            duration_seconds=dur,
            output_data=output_data,
            error_message=error_message,
            findings=findings or [],
        )

    # Gate 1: Approval check for controlled active / high-risk tests
    if requires_approval and not approved:
        return _finish(
            TestStatus.BLOCKED,
            None,
            None,
            {"reason": "Requires explicit human approval before execution", "access_mode": access_mode},
            "policy-gate-1.0",
            "Blocked: explicit authorization/approval required for active or high-risk test.",
        )

    # Gate 2: Access-mode prerequisite checks (never mark unexecuted as passed!)
    if access_mode == "authenticated" and not has_credentials:
        return _finish(
            TestStatus.BLOCKED,
            None,
            None,
            {"reason": "Requires authorised test account credentials", "access_mode": access_mode},
            "policy-gate-1.0",
            "Blocked: authenticated test credentials not configured for this website.",
        )

    if access_mode in ("source_code", "infrastructure") and not has_repo_access:
        return _finish(
            TestStatus.BLOCKED,
            None,
            None,
            {"reason": f"Requires {access_mode} integration", "access_mode": access_mode},
            "policy-gate-1.0",
            f"Blocked: {access_mode} access not connected.",
        )

    if td.mode.value == "manual" or adapter == "manual_checklist":
        return _finish(
            TestStatus.SKIPPED,
            None,
            None,
            {"reason": "Manual-assisted verification required", "checklist": td.description},
            "manual-checklist-1.0",
            "Skipped automated run: requires manual QA verification and sign-off.",
        )

    # Network fetch failure check
    if snap.fetch_error and adapter not in ("tls_check",):
        return _finish(
            TestStatus.FAILED,
            False,
            0,
            {"error": snap.fetch_error},
            "httpx-0.29.0",
            f"Target unreachable: {snap.fetch_error}",
            findings=[{
                "title": f"Target unreachable during {td.name}",
                "description": f"Could not fetch {snap.target_url}: {snap.fetch_error}",
                "severity": FindingSeverity.CRITICAL,
                "affected_url": snap.target_url,
                "recommended_fix": "Verify DNS, firewall rules, and server availability.",
            }],
        )

    num = td.checklist_number
    findings: List[Dict[str, Any]] = []
    parsed = snap.parsed

    # --- Adapter: http_check ---
    if adapter == "http_check":
        if num == 67 or num == 4 or num == 5:  # HTTP status, Smoke, Sanity
            ok = snap.status_code is not None and 200 <= snap.status_code < 400
            if not ok:
                findings.append({
                    "title": f"Unexpected HTTP status {snap.status_code}",
                    "description": f"{snap.target_url} returned HTTP {snap.status_code}.",
                    "severity": FindingSeverity.HIGH,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Ensure the primary endpoint returns HTTP 200 OK.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 20,
                {"status_code": snap.status_code, "response_time_ms": snap.response_time_ms, "final_url": snap.final_url},
                f"httpx/{httpx.__version__}",
                findings=findings,
            )

        if num == 14:  # Error handling (404 probe)
            ok = snap.not_found_status == 404
            if not ok:
                findings.append({
                    "title": f"Non-standard 404 handling (returned HTTP {snap.not_found_status})",
                    "description": "Probing a non-existent URL did not return HTTP 404 Not Found.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Configure the web server/app to return proper 404 status codes for unknown routes.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 60,
                {"not_found_probe_status": snap.not_found_status},
                f"httpx/{httpx.__version__}",
                findings=findings,
            )

        if num == 56:  # URL & redirect testing
            hops = len(snap.redirect_chain)
            ok = hops <= 2
            if not ok:
                findings.append({
                    "title": f"Excessive redirect chain ({hops} hops)",
                    "description": f"Redirect chain: {' -> '.join(snap.redirect_chain)}",
                    "severity": FindingSeverity.MEDIUM,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Reduce redirect hops to 1 or fewer.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 65,
                {"redirect_hops": hops, "redirect_chain": snap.redirect_chain},
                f"httpx/{httpx.__version__}",
                findings=findings,
            )

        if num == 71:  # Cache testing
            cc = snap.headers.get("cache-control")
            etag = snap.headers.get("etag")
            ok = bool(cc or etag)
            if not ok:
                findings.append({
                    "title": "Missing Cache-Control and ETag headers",
                    "description": "No Cache-Control or ETag header detected on the primary response.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Add explicit Cache-Control directives for static assets and cacheable responses.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 70,
                {"cache_control": cc, "etag": etag},
                f"httpx/{httpx.__version__}",
                findings=findings,
            )

        if num in (34, 68):  # Network perf / Uptime probe
            ok = snap.status_code is not None and snap.status_code < 500 and snap.response_time_ms < 5000
            score = max(10, min(100, int(100 - (snap.response_time_ms / 50))))
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                score,
                {"response_time_ms": snap.response_time_ms, "status_code": snap.status_code},
                f"httpx/{httpx.__version__}",
            )

    # --- Adapter: tls_check ---
    if adapter == "tls_check":
        if num == 72:  # DNS testing
            ok = len(snap.dns_ips) > 0
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 0,
                {"resolved_ips": snap.dns_ips},
                "python-socket-dns/1.0",
            )
        if snap.scheme != "https":
            findings.append({
                "title": "Website is not using HTTPS",
                "description": f"{snap.target_url} uses unencrypted HTTP.",
                "severity": FindingSeverity.CRITICAL,
                "affected_url": snap.target_url,
                "recommended_fix": "Enable TLS/HTTPS and redirect all HTTP traffic to HTTPS.",
            })
            return _finish(TestStatus.FAILED, False, 0, {"scheme": snap.scheme}, "python-ssl/1.0", findings=findings)

        tls_err = snap.tls_info.get("error")
        days_left = snap.tls_info.get("days_until_expiry")
        ok = tls_err is None and (days_left is None or days_left > 14)
        if tls_err:
            findings.append({
                "title": "TLS handshake/certificate error",
                "description": tls_err,
                "severity": FindingSeverity.CRITICAL,
                "affected_url": snap.target_url,
                "recommended_fix": "Install a valid TLS certificate trusted by standard root CAs.",
            })
        elif days_left is not None and days_left <= 14:
            findings.append({
                "title": f"TLS certificate expiring soon ({days_left} days)",
                "description": f"Certificate expires on {snap.tls_info.get('not_after')}.",
                "severity": FindingSeverity.HIGH,
                "affected_url": snap.target_url,
                "recommended_fix": "Renew the TLS certificate before expiration.",
            })
        return _finish(
            TestStatus.PASSED if ok else TestStatus.FAILED,
            ok,
            100 if ok else 30,
            snap.tls_info,
            f"python-ssl/{ssl.OPENSSL_VERSION}",
            findings=findings,
        )

    # --- Adapter: header_security ---
    if adapter == "header_security":
        if num == 39:  # CSRF / Cookie flags
            insecure_cookies = [c["name"] for c in snap.cookies_meta if not c["secure"] or not c["httponly"]]
            ok = len(insecure_cookies) == 0
            if not ok:
                findings.append({
                    "title": "Cookies missing Secure or HttpOnly flags",
                    "description": f"Cookies lacking Secure/HttpOnly: {', '.join(insecure_cookies)}",
                    "severity": FindingSeverity.MEDIUM,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Set Secure, HttpOnly, and SameSite=Lax/Strict on session cookies.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 65,
                {"cookies_checked": len(snap.cookies_meta), "insecure_cookies": insecure_cookies},
                "uwtp-header-inspector/1.0",
                findings=findings,
            )

        required_headers = [
            ("strict-transport-security", FindingSeverity.MEDIUM, "Add Strict-Transport-Security (HSTS) header."),
            ("content-security-policy", FindingSeverity.MEDIUM, "Configure a Content-Security-Policy (CSP) header."),
            ("x-content-type-options", FindingSeverity.LOW, "Add X-Content-Type-Options: nosniff."),
            ("x-frame-options", FindingSeverity.LOW, "Add X-Frame-Options: DENY or SAMEORIGIN (or CSP frame-ancestors)."),
            ("referrer-policy", FindingSeverity.INFORMATIONAL, "Add Referrer-Policy: strict-origin-when-cross-origin."),
        ]
        missing = []
        for hdr, sev, fix in required_headers:
            if hdr not in snap.headers:
                missing.append(hdr)
                findings.append({
                    "title": f"Missing security header: {hdr}",
                    "description": f"The HTTP response from {snap.target_url} did not include '{hdr}'.",
                    "severity": sev,
                    "affected_url": snap.target_url,
                    "recommended_fix": fix,
                })
        score = max(0, 100 - len(missing) * 18)
        ok = len(missing) <= 1
        return _finish(
            TestStatus.PASSED if ok else TestStatus.FAILED,
            ok,
            score,
            {"present_headers": [h for h, _, _ in required_headers if h not in missing], "missing_headers": missing},
            "uwtp-header-inspector/1.0",
            findings=findings,
        )

    # --- Adapter: seo_crawler ---
    if adapter == "seo_crawler" and parsed is not None:
        if num == 48:  # Meta tags
            has_title = bool(parsed.title)
            has_desc = bool(parsed.meta_description)
            ok = has_title and has_desc
            if not has_title:
                findings.append({
                    "title": "Missing <title> tag",
                    "description": "Page does not have a non-empty <title> element.",
                    "severity": FindingSeverity.HIGH,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Add a concise, unique <title> tag (50-60 characters).",
                })
            if not has_desc:
                findings.append({
                    "title": "Missing meta description",
                    "description": "Page is missing <meta name='description'>.",
                    "severity": FindingSeverity.MEDIUM,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Add a descriptive <meta name='description'> tag (120-160 characters).",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else (60 if has_title or has_desc else 20),
                {"title": parsed.title, "meta_description": parsed.meta_description},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        if num == 49:  # Sitemap
            ok = snap.sitemap_valid_xml
            if not ok:
                findings.append({
                    "title": "XML sitemap missing or invalid",
                    "description": f"/sitemap.xml returned HTTP {snap.sitemap_status}.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Publish a valid XML sitemap at /sitemap.xml.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 50,
                {"sitemap_status": snap.sitemap_status, "valid_xml": snap.sitemap_valid_xml},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        if num == 50:  # Robots.txt
            ok = snap.robots_status == 200
            if not ok:
                findings.append({
                    "title": "robots.txt not found",
                    "description": f"/robots.txt returned HTTP {snap.robots_status}.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Add a /robots.txt file specifying crawl directives and sitemap location.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 60,
                {"robots_status": snap.robots_status},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        if num in (8, 51, 65):  # Navigation / Broken links
            ok = len(snap.broken_links) == 0
            if not ok:
                findings.append({
                    "title": f"{len(snap.broken_links)} broken link(s) detected",
                    "description": f"Broken links found: {json.dumps(snap.broken_links[:5])}",
                    "severity": FindingSeverity.HIGH,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Fix or remove broken links returning HTTP 4xx/5xx.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 40,
                {"checked_links": snap.checked_links_count, "broken_links": snap.broken_links},
                "uwtp-link-checker/1.0",
                findings=findings,
            )

        if num in (22, 55, 66):  # Image testing / Image SEO / Image availability
            missing_alt = [img for img in parsed.images if img.get("alt") is None]
            ok = len(snap.broken_images) == 0 and len(missing_alt) == 0
            if snap.broken_images:
                findings.append({
                    "title": f"{len(snap.broken_images)} broken image(s)",
                    "description": f"Images failed to load: {', '.join(snap.broken_images[:5])}",
                    "severity": FindingSeverity.MEDIUM,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Restore missing image assets or update image URLs.",
                })
            if missing_alt:
                findings.append({
                    "title": f"{len(missing_alt)} image(s) missing alt attribute",
                    "description": "Images without alt attributes harm both SEO and screen-reader accessibility.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Provide descriptive alt text (or alt='' for decorative images).",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 65,
                {"total_images": len(parsed.images), "broken_images": snap.broken_images, "missing_alt_count": len(missing_alt)},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        if num == 52:  # Structured data
            ok = len(parsed.json_ld_blocks) > 0
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 70,
                {"json_ld_count": len(parsed.json_ld_blocks)},
                "uwtp-seo-crawler/1.0",
            )

        if num == 53:  # Canonical
            ok = bool(parsed.canonical_url)
            if not ok:
                findings.append({
                    "title": "Missing canonical link tag",
                    "description": "No <link rel='canonical'> tag found.",
                    "severity": FindingSeverity.LOW,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Add <link rel='canonical' href='...'> to prevent duplicate content indexing.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 75,
                {"canonical_url": parsed.canonical_url},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        if num == 54:  # Mobile SEO
            ok = bool(parsed.meta_viewport and "width=device-width" in parsed.meta_viewport)
            if not ok:
                findings.append({
                    "title": "Missing responsive viewport meta tag",
                    "description": "Page lacks <meta name='viewport' content='width=device-width, initial-scale=1'>.",
                    "severity": FindingSeverity.MEDIUM,
                    "affected_url": snap.target_url,
                    "recommended_fix": "Include a standard responsive viewport meta tag in <head>.",
                })
            return _finish(
                TestStatus.PASSED if ok else TestStatus.FAILED,
                ok,
                100 if ok else 50,
                {"meta_viewport": parsed.meta_viewport},
                "uwtp-seo-crawler/1.0",
                findings=findings,
            )

        # General Technical SEO / Content / Resource optimization (47, 64, 33)
        html_kb = round(len(snap.html.encode("utf-8")) / 1024.0, 2)
        ok = parsed.text_len > 20 and snap.status_code == 200
        return _finish(
            TestStatus.PASSED if ok else TestStatus.FAILED,
            ok,
            95 if ok else 40,
            {"html_size_kb": html_kb, "text_length": parsed.text_len, "links_found": len(parsed.links)},
            "uwtp-seo-crawler/1.0",
        )

    # --- Adapter: html_validator ---
    if adapter == "html_validator" and parsed is not None:
        dup_ids = len(parsed.ids) - len(set(parsed.ids))
        ok = parsed.has_doctype and dup_ids == 0
        if not parsed.has_doctype:
            findings.append({
                "title": "Missing HTML5 DOCTYPE declaration",
                "description": "Document does not start with <!DOCTYPE html>.",
                "severity": FindingSeverity.LOW,
                "affected_url": snap.target_url,
                "recommended_fix": "Add <!DOCTYPE html> as the first line of the HTML response.",
            })
        if dup_ids > 0:
            findings.append({
                "title": f"{dup_ids} duplicate element ID(s) found",
                "description": "Duplicate HTML id attributes break DOM scripting and accessibility label associations.",
                "severity": FindingSeverity.MEDIUM,
                "affected_url": snap.target_url,
                "recommended_fix": "Ensure every id attribute on the page is unique.",
            })
        return _finish(
            TestStatus.PASSED if ok else TestStatus.FAILED,
            ok,
            100 if ok else 70,
            {"has_doctype": parsed.has_doctype, "duplicate_ids": dup_ids, "headings": parsed.headings[:15]},
            "uwtp-html5-parser/1.0",
            findings=findings,
        )

    # --- Adapter: axe_core (HTML Accessibility Audit) ---
    if adapter == "axe_core" and parsed is not None:
        unlabeled_inputs = [
            inp for inp in parsed.inputs
            if not (inp.get("aria_label") or (inp.get("id") and inp["id"] in parsed.labels_for))
        ]
        missing_alt = [img for img in parsed.images if img.get("alt") is None]
        issues = []
        if not parsed.html_lang:
            issues.append("Missing lang attribute on <html>")
            findings.append({
                "title": "Missing html[lang] attribute",
                "description": "The <html> element has no lang attribute (WCAG 3.1.1).",
                "severity": FindingSeverity.MEDIUM,
                "affected_url": snap.target_url,
                "recommended_fix": "Add lang='en' (or appropriate BCP 47 language code) to <html>.",
            })
        if unlabeled_inputs:
            issues.append(f"{len(unlabeled_inputs)} form control(s) without <label> or aria-label")
            findings.append({
                "title": f"{len(unlabeled_inputs)} unlabeled form input(s)",
                "description": "Form controls lack associated <label for=...> or aria-label (WCAG 1.3.1 / 4.1.2).",
                "severity": FindingSeverity.HIGH,
                "affected_url": snap.target_url,
                "recommended_fix": "Associate every form input with a <label> or aria-label.",
            })
        if missing_alt:
            issues.append(f"{len(missing_alt)} image(s) missing alt attribute")
        ok = len(issues) == 0
        score = max(30, 100 - len(issues) * 20)
        return _finish(
            TestStatus.PASSED if ok else TestStatus.FAILED,
            ok,
            score,
            {"html_lang": parsed.html_lang, "landmarks": parsed.landmarks, "unlabeled_inputs": len(unlabeled_inputs), "missing_alt": len(missing_alt)},
            "uwtp-wcag-audit/1.0",
            findings=findings,
        )

    # --- Adapter: external CLI tools (playwright, lighthouse, zap, k6, trivy, gitleaks) ---
    cli_map = {
        "playwright": "playwright",
        "lighthouse": "lighthouse",
        "zap": "zap.sh",
        "k6": "k6",
        "trivy": "trivy",
        "gitleaks": "gitleaks",
    }
    cli_bin = cli_map.get(adapter)
    if cli_bin and not _check_cli_available(cli_bin):
        # For Lighthouse / Playwright basic checks, report honest BLOCKED status
        return _finish(
            TestStatus.BLOCKED,
            None,
            None,
            {"reason": f"Tool binary '{cli_bin}' is not installed in this worker environment", "adapter": adapter},
            f"{adapter}-unavailable",
            f"Blocked: '{cli_bin}' CLI/browser runtime not installed in local worker.",
        )

    return _finish(
        TestStatus.INCONCLUSIVE,
        None,
        None,
        {"adapter": adapter, "note": "Adapter execution did not produce a deterministic outcome"},
        f"{adapter}-1.0",
        "Inconclusive: adapter requires additional runtime configuration.",
    )
