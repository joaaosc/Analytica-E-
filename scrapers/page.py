"""Lightweight HTML page fetching and text extraction."""

from __future__ import annotations

from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; PID-Decarbonization-MVP/0.1; "
        "+https://example.org/pid)"
    )
}


@dataclass(frozen=True)
class PageContent:
    """Text extracted from one URL."""

    url: str
    title: str
    text: str
    status_code: int | None = None
    error: str | None = None


def fetch_page_text(
    url: str,
    session: requests.Session | None = None,
    timeout: int = 20,
    max_chars: int = 80_000,
) -> PageContent:
    """Fetch one HTML page and extract readable text.

    Non-HTML URLs, blocked pages and timeouts are returned as PageContent with
    an error instead of raising. That keeps the whole collection job running.
    """

    http = session or requests.Session()

    try:
        response = http.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )
        status_code = response.status_code
        response.raise_for_status()
    except requests.RequestException as exc:
        return PageContent(url=url, title="", text="", error=str(exc))

    content_type = response.headers.get("content-type", "").lower()
    if content_type and "html" not in content_type and "text/plain" not in content_type:
        return PageContent(
            url=url,
            title="",
            text="",
            status_code=status_code,
            error=f"Conteudo nao HTML ignorado: {content_type}",
        )

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    text = soup.get_text(" ", strip=True)
    text = " ".join(text.split())

    return PageContent(
        url=url,
        title=title,
        text=text[:max_chars],
        status_code=status_code,
    )
