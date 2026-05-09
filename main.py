"""PID data collection MVP.

Collects lightweight structured data about research centers related to energy
transition, mining, industry and decarbonization.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

import requests

from processors.config import INSTITUTION_SEEDS, KEYWORDS, InstitutionSeed
from processors.dataset import deduplicate_records, normalize_url, save_csv, save_geojson
from processors.text import detect_city, detect_keywords
from scrapers.page import PageContent, fetch_page_text
from scrapers.search import DuckDuckGoSearcher, SearchResult


def build_record(
    seed: InstitutionSeed,
    result: SearchResult,
    page: PageContent,
) -> dict[str, Any] | None:
    """Build one structured record from search and page data."""

    detection_text = " ".join(
        [
            result.title,
            result.snippet,
            page.title,
            page.text,
        ]
    )
    detected_keywords = detect_keywords(detection_text, KEYWORDS)

    # Keep only results that still contain one of the target themes.
    if not detected_keywords:
        return None

    city, state, latitude, longitude = detect_city(detection_text, fallback=seed)

    return {
        "institution": seed.name,
        "city": city,
        "state": state,
        "country": seed.country,
        "url": normalize_url(result.url),
        "page_title": page.title or result.title,
        "source_keyword": result.source_keyword,
        "detected_keywords": "; ".join(detected_keywords),
        "search_query": result.query,
        "search_snippet": result.snippet,
        "status_code": page.status_code,
        "fetch_error": page.error,
        "latitude": latitude,
        "longitude": longitude,
    }


def collect_records(
    max_results_per_query: int,
    search_delay: float,
    request_delay: float,
    fetch_pages: bool,
    ddgs_timeout: int,
    use_ddgs: bool,
    ddgs_backend: str,
) -> list[dict[str, Any]]:
    """Run the complete collection flow."""

    searcher = DuckDuckGoSearcher(
        max_results=max_results_per_query,
        backend=ddgs_backend,
        ddgs_timeout=ddgs_timeout,
        use_ddgs=use_ddgs,
    )
    session = requests.Session()
    records: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for seed in INSTITUTION_SEEDS:
        print(f"[INFO] Coletando seed: {seed.name}", flush=True)

        for keyword in KEYWORDS:
            results = searcher.search(seed.name, keyword)
            print(
                f"[INFO] {seed.name} | {keyword}: {len(results)} resultado(s)",
                flush=True,
            )

            for result in results:
                url = normalize_url(result.url)
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)

                if fetch_pages:
                    page = fetch_page_text(url, session=session)
                    if request_delay > 0:
                        time.sleep(request_delay)
                else:
                    page = PageContent(
                        url=url,
                        title=result.title,
                        text=result.snippet,
                        error="Busca sem fetch da pagina",
                    )

                record = build_record(seed, result, page)
                if record:
                    records.append(record)

            if search_delay > 0:
                time.sleep(search_delay)

    return deduplicate_records(records)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Coletor MVP para o PID.")
    parser.add_argument(
        "--max-results-per-query",
        type=int,
        default=3,
        help="Numero maximo de resultados por combinacao universidade/keyword.",
    )
    parser.add_argument(
        "--search-delay",
        type=float,
        default=1.0,
        help="Pausa em segundos entre buscas para reduzir bloqueios.",
    )
    parser.add_argument(
        "--request-delay",
        type=float,
        default=0.5,
        help="Pausa em segundos entre fetches de paginas.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Diretorio de saida.",
    )
    parser.add_argument(
        "--no-fetch-pages",
        action="store_true",
        help="Usa apenas titulo/snippet da busca, sem abrir paginas encontradas.",
    )
    parser.add_argument(
        "--ddgs-timeout",
        type=int,
        default=6,
        help="Timeout curto para DDGS antes de usar fallback HTML.",
    )
    parser.add_argument(
        "--ddgs-backend",
        default="auto",
        help="Backend do DDGS. Ex.: auto, duckduckgo, google, brave.",
    )
    parser.add_argument(
        "--no-ddgs",
        action="store_true",
        help="Pula DDGS e usa diretamente o fallback HTML do DuckDuckGo.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    records = collect_records(
        max_results_per_query=args.max_results_per_query,
        search_delay=args.search_delay,
        request_delay=args.request_delay,
        fetch_pages=not args.no_fetch_pages,
        ddgs_timeout=args.ddgs_timeout,
        use_ddgs=not args.no_ddgs,
        ddgs_backend=args.ddgs_backend,
    )

    csv_path = args.output_dir / "research_centers.csv"
    geojson_path = args.output_dir / "research_centers.geojson"

    save_csv(records, csv_path)
    save_geojson(records, geojson_path)

    print(f"[OK] Registros salvos: {len(records)}", flush=True)
    print(f"[OK] CSV: {csv_path}", flush=True)
    print(f"[OK] GeoJSON: {geojson_path}", flush=True)


if __name__ == "__main__":
    main()
