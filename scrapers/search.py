"""Lightweight web search using DDGS with a DuckDuckGo HTML fallback.

This module intentionally keeps search simple. It builds queries, normalizes
results and isolates DDGS so native dependency failures do not stop the MVP.
"""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

import requests
from bs4 import BeautifulSoup


SEARCH_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; PID-Decarbonization-MVP/0.1; "
        "+https://example.org/pid)"
    )
}


@dataclass(frozen=True)
class SearchResult:
    """Normalized search result returned by DDGS or DuckDuckGo HTML."""

    title: str
    url: str
    snippet: str
    query: str
    source_keyword: str


def build_research_query(institution: str, keyword: str) -> str:
    """Build the primary search query for backward compatibility."""

    return build_research_queries(institution, keyword)[0]


def build_research_queries(institution: str, keyword: str) -> tuple[str, str]:
    """Build lightweight query variants equivalent to lab OR research group."""

    return (
        f"{institution} {keyword} laboratório",
        f'{institution} {keyword} "grupo de pesquisa"',
    )


class DuckDuckGoSearcher:
    """Small wrapper around DDGS with defensive fallback behavior."""

    def __init__(
        self,
        max_results: int = 3,
        region: str = "br-pt",
        backend: str = "auto",
        timeout: int = 20,
        ddgs_timeout: int = 6,
        use_ddgs: bool = True,
        fallback_to_html: bool = True,
    ) -> None:
        self.max_results = max_results
        self.region = region
        self.backend = backend
        self.timeout = timeout
        self.ddgs_timeout = ddgs_timeout
        self.use_ddgs = use_ddgs
        self.fallback_to_html = fallback_to_html
        self._reported_ddgs_error = False

    def search(self, institution: str, keyword: str) -> list[SearchResult]:
        """Run a search and return normalized results.

        DDGS is tried first. If it fails, the code falls back to DuckDuckGo's
        lightweight HTML endpoint using requests + BeautifulSoup.
        """

        results: list[SearchResult] = []
        seen_urls: set[str] = set()

        for query in build_research_queries(institution, keyword):
            query_results = self._search_one_query(query, keyword)
            for result in query_results:
                if result.url in seen_urls:
                    continue
                seen_urls.add(result.url)
                results.append(result)

                if len(results) >= self.max_results:
                    return results

        return results

    def _search_one_query(self, query: str, keyword: str) -> list[SearchResult]:
        """Run one concrete query through DDGS, then fallback if needed."""

        if self.use_ddgs:
            try:
                results = self._search_with_ddgs_subprocess(query, keyword)
                if results:
                    return results
            except RuntimeError as exc:
                if not self.fallback_to_html:
                    print(f"[WARN] Busca DDGS falhou para '{query}': {exc}")
                    return []
                if not self._reported_ddgs_error and not _is_no_results_error(str(exc)):
                    print(
                        "[WARN] DDGS falhou; usando fallback HTML do DuckDuckGo "
                        f"para proximas buscas. Causa: {exc}",
                        flush=True,
                    )
                    self._reported_ddgs_error = True
                    self.use_ddgs = False

        try:
            return self._search_duckduckgo_html(query, keyword)
        except Exception as exc:  # noqa: BLE001 - keep MVP resilient.
            print(f"[WARN] Busca HTML falhou para '{query}': {exc}", flush=True)
            return []

    def _search_with_ddgs_subprocess(
        self,
        query: str,
        keyword: str,
    ) -> list[SearchResult]:
        """Run DDGS in a child process.

        The current DDGS dependency uses a native HTTP client. On some macOS
        sandboxed or non-interactive contexts that client can panic while
        loading keychain certificates. A subprocess keeps that panic isolated so
        the main collection pipeline can fall back cleanly.
        """

        command = [
            sys.executable,
            "-m",
            "scrapers.ddgs_runner",
            "--query",
            query,
            "--region",
            self.region,
            "--backend",
            self.backend,
            "--max-results",
            str(self.max_results),
            "--timeout",
            str(self.ddgs_timeout),
        ]

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                check=False,
                text=True,
                timeout=self.ddgs_timeout + 2,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"timeout apos {exc.timeout}s") from exc

        if completed.returncode != 0:
            message = _compact_error(completed.stderr or completed.stdout)
            raise RuntimeError(message or f"processo retornou {completed.returncode}")

        try:
            raw_results = json.loads(completed.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError("saida DDGS invalida") from exc

        return [
            self._normalize_result(item, query=query, keyword=keyword)
            for item in list(raw_results or [])
            if self._extract_url(item)
        ]

    def _search_duckduckgo_html(
        self,
        query: str,
        keyword: str,
    ) -> list[SearchResult]:
        """Fallback search against DuckDuckGo's lightweight HTML endpoint."""

        response = requests.post(
            "https://html.duckduckgo.com/html/",
            data={"q": query, "l": self.region},
            headers=SEARCH_HEADERS,
            timeout=self.timeout,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results: list[SearchResult] = []
        seen_urls: set[str] = set()

        for item in soup.select(".result__body"):
            link = item.select_one("a.result__a")
            if not link:
                continue

            url = _unwrap_duckduckgo_url(str(link.get("href") or ""))
            if not url or url in seen_urls:
                continue

            snippet = item.select_one(".result__snippet")
            seen_urls.add(url)
            results.append(
                SearchResult(
                    title=link.get_text(" ", strip=True),
                    url=url,
                    snippet=snippet.get_text(" ", strip=True) if snippet else "",
                    query=query,
                    source_keyword=keyword,
                )
            )

            if len(results) >= self.max_results:
                break

        return results

    @staticmethod
    def _extract_url(item: dict[str, Any]) -> str:
        return str(item.get("href") or item.get("url") or "").strip()

    def _normalize_result(
        self,
        item: dict[str, Any],
        query: str,
        keyword: str,
    ) -> SearchResult:
        return SearchResult(
            title=str(item.get("title") or "").strip(),
            url=self._extract_url(item),
            snippet=str(item.get("body") or item.get("snippet") or "").strip(),
            query=query,
            source_keyword=keyword,
        )


def _unwrap_duckduckgo_url(url: str) -> str:
    """Extract target URL from DuckDuckGo redirect URLs when needed."""

    parsed = urlparse(url)
    query_params = parse_qs(parsed.query)

    if "uddg" in query_params and query_params["uddg"]:
        return unquote(query_params["uddg"][0]).strip()

    return url.strip()


def _compact_error(message: str, max_length: int = 220) -> str:
    """Return a single-line error message suitable for pipeline logs."""

    lines = [line.strip() for line in message.splitlines() if line.strip()]
    compact = " | ".join(lines)
    if len(compact) > max_length:
        return compact[: max_length - 3] + "..."
    return compact


def _is_no_results_error(message: str) -> bool:
    """Identify DDGS no-result responses, which should not be noisy."""

    return "No results found" in message
