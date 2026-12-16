import ipaddress
import os
import socket
from urllib.parse import urljoin, urlparse

import httpx
import trafilatura


def web_search(query: str, limit: int = 4) -> list[dict]:
    """Search through a self-hosted SearXNG instance."""
    base = os.getenv("SEARXNG_URL", "http://localhost:8888")
    r = httpx.get(f"{base}/search", params={"q": query, "format": "json"}, timeout=30)
    r.raise_for_status()
    return [
        {"title": x.get("title", ""), "url": x["url"], "snippet": x.get("content", "")}
        for x in r.json().get("results", [])[:limit]
    ]


def _is_public(url: str) -> bool:
    """Reject non-web and internal addresses (basic SSRF guard)."""
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    try:
        infos = socket.getaddrinfo(p.hostname, None)
    except OSError:
        return False
    return all(ipaddress.ip_address(i[4][0]).is_global for i in infos)


def fetch_page(url: str, max_chars: int = 4000) -> str:
    """Return the main text of a web page, or '' if it cannot be read."""
    try:
        for _ in range(4):  # follow redirects by hand so each hop is checked
            if not _is_public(url):
                return ""
            r = httpx.get(url, timeout=20, headers={"User-Agent": "ResearchAgent/1.0"})
            if not r.is_redirect:
                break
            url = urljoin(url, r.headers["location"])
        r.raise_for_status()
        return (trafilatura.extract(r.text) or "")[:max_chars]
    except (httpx.HTTPError, KeyError, ValueError):
        return ""
