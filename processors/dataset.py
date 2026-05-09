"""Dataset assembly and exports for CSV and GeoJSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urldefrag

import pandas as pd


OUTPUT_COLUMNS = [
    "institution",
    "city",
    "state",
    "country",
    "url",
    "page_title",
    "source_keyword",
    "detected_keywords",
    "search_query",
    "search_snippet",
    "status_code",
    "fetch_error",
    "latitude",
    "longitude",
]


def normalize_url(url: str) -> str:
    """Normalize URLs enough to remove obvious duplicates."""

    clean_url, _fragment = urldefrag(url.strip())
    return clean_url.rstrip("/")


def deduplicate_records(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate by URL while preserving the first occurrence."""

    seen: set[str] = set()
    unique: list[dict[str, Any]] = []

    for record in records:
        url = normalize_url(str(record.get("url", "")))
        if not url or url in seen:
            continue
        seen.add(url)
        record["url"] = url
        unique.append(record)

    return unique


def records_to_dataframe(records: Iterable[dict[str, Any]]) -> pd.DataFrame:
    """Convert records to a stable dataframe schema."""

    dataframe = pd.DataFrame(records)
    for column in OUTPUT_COLUMNS:
        if column not in dataframe.columns:
            dataframe[column] = None

    if dataframe.empty:
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    dataframe = dataframe[OUTPUT_COLUMNS]
    return dataframe.sort_values(
        by=["institution", "city", "source_keyword", "url"],
        kind="stable",
    )


def save_csv(records: Iterable[dict[str, Any]], output_path: Path) -> None:
    """Save records as CSV."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataframe = records_to_dataframe(records)
    dataframe.to_csv(output_path, index=False, encoding="utf-8")


def save_geojson(records: Iterable[dict[str, Any]], output_path: Path) -> None:
    """Save records as GeoJSON FeatureCollection without requiring geopandas."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    features: list[dict[str, Any]] = []

    for record in records:
        latitude = record.get("latitude")
        longitude = record.get("longitude")
        if latitude is None or longitude is None:
            continue

        properties = {
            key: value
            for key, value in record.items()
            if key not in {"latitude", "longitude"}
        }

        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [float(longitude), float(latitude)],
                },
                "properties": properties,
            }
        )

    geojson = {
        "type": "FeatureCollection",
        "features": features,
    }

    output_path.write_text(
        json.dumps(geojson, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
