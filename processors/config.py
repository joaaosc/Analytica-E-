"""Static configuration for the PID data collection MVP."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InstitutionSeed:
    """Seed institution with a pragmatic territorial fallback."""

    name: str
    city: str
    state: str
    latitude: float
    longitude: float
    country: str = "Brasil"


INSTITUTION_SEEDS: tuple[InstitutionSeed, ...] = (
    InstitutionSeed("UFRJ", "Rio de Janeiro", "RJ", -22.9068, -43.1729),
    InstitutionSeed("UFMG", "Belo Horizonte", "MG", -19.9167, -43.9345),
    InstitutionSeed("UFOP", "Ouro Preto", "MG", -20.3856, -43.5036),
    InstitutionSeed("USP", "São Paulo", "SP", -23.5505, -46.6333),
    InstitutionSeed("SENAI", "Brasília", "DF", -15.7939, -47.8828),
    InstitutionSeed("CETEM", "Rio de Janeiro", "RJ", -22.9068, -43.1729),
)

KEYWORDS: tuple[str, ...] = (
    "transição energética",
    "descarbonização",
    "hidrogênio",
    "biomassa",
    "mineração",
    "siderurgia",
    "eficiência energética",
    "energia",
    "indústria",
)

# Small gazetteer for MVP geocoding. Expand this list as PID coverage grows.
CITY_COORDS: dict[str, tuple[str, float, float]] = {
    "Belo Horizonte": ("MG", -19.9167, -43.9345),
    "Brasília": ("DF", -15.7939, -47.8828),
    "Campinas": ("SP", -22.9056, -47.0608),
    "Curitiba": ("PR", -25.4290, -49.2671),
    "Florianópolis": ("SC", -27.5949, -48.5482),
    "Fortaleza": ("CE", -3.7319, -38.5267),
    "Ipatinga": ("MG", -19.4703, -42.5476),
    "Itajubá": ("MG", -22.4256, -45.4528),
    "Macaé": ("RJ", -22.3768, -41.7848),
    "Ouro Preto": ("MG", -20.3856, -43.5036),
    "Porto Alegre": ("RS", -30.0346, -51.2177),
    "Recife": ("PE", -8.0476, -34.8770),
    "Rio de Janeiro": ("RJ", -22.9068, -43.1729),
    "Salvador": ("BA", -12.9777, -38.5016),
    "São Carlos": ("SP", -22.0087, -47.8909),
    "São Paulo": ("SP", -23.5505, -46.6333),
    "Serra": ("ES", -20.1286, -40.3078),
    "Vitória": ("ES", -20.2976, -40.2958),
    "Volta Redonda": ("RJ", -22.5202, -44.0996),
}
