"""Text normalization and simple keyword/city detection."""

from __future__ import annotations

import re
import unicodedata

from processors.config import CITY_COORDS, KEYWORD_SYNONYMS, InstitutionSeed


def strip_accents(value: str) -> str:
    """Remove accents while preserving ASCII letters for robust matching."""

    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def normalize_text(value: str) -> str:
    """Normalize text for simple keyword detection."""

    value = strip_accents(value).lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def detect_keywords(text: str, keywords: tuple[str, ...]) -> list[str]:
    """Detect configured keywords and their synonyms."""

    normalized_text = f" {normalize_text(text)} "
    detected: list[str] = []

    for keyword in keywords:
        terms = (keyword, *KEYWORD_SYNONYMS.get(keyword, ()))
        normalized_terms = [normalize_text(term) for term in terms]
        if any(f" {term} " in normalized_text for term in normalized_terms):
            detected.append(keyword)

    return detected


def detect_city(
    text: str,
    fallback: InstitutionSeed,
) -> tuple[str, str, float, float]:
    """Detect a known city in text, otherwise use the seed location."""

    normalized_text = f" {normalize_text(text)} "

    # Longest names first avoids matching partial names before complete ones.
    for city in sorted(CITY_COORDS, key=len, reverse=True):
        if f" {normalize_text(city)} " in normalized_text:
            state, latitude, longitude = CITY_COORDS[city]
            return city, state, latitude, longitude

    return fallback.city, fallback.state, fallback.latitude, fallback.longitude
