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
    aliases: tuple[str, ...] = ()
    domains: tuple[str, ...] = ()


INSTITUTION_SEEDS: tuple[InstitutionSeed, ...] = (
    InstitutionSeed(
        "UFRJ",
        "Rio de Janeiro",
        "RJ",
        -22.9068,
        -43.1729,
        aliases=("Universidade Federal do Rio de Janeiro", "COPPE UFRJ"),
        domains=("ufrj.br", "coppe.ufrj.br"),
    ),
    InstitutionSeed(
        "UFMG",
        "Belo Horizonte",
        "MG",
        -19.9167,
        -43.9345,
        aliases=("Universidade Federal de Minas Gerais",),
        domains=("ufmg.br",),
    ),
    InstitutionSeed(
        "UFOP",
        "Ouro Preto",
        "MG",
        -20.3856,
        -43.5036,
        aliases=("Universidade Federal de Ouro Preto",),
        domains=("ufop.br",),
    ),
    InstitutionSeed(
        "USP",
        "São Paulo",
        "SP",
        -23.5505,
        -46.6333,
        aliases=("Universidade de São Paulo", "Universidade de Sao Paulo"),
        domains=("usp.br",),
    ),
    InstitutionSeed(
        "SENAI",
        "Brasília",
        "DF",
        -15.7939,
        -47.8828,
        aliases=("Serviço Nacional de Aprendizagem Industrial", "SENAI CIMATEC"),
        domains=("senai.br", "portaldaindustria.com.br", "senaicimatec.com.br"),
    ),
    InstitutionSeed(
        "CETEM",
        "Rio de Janeiro",
        "RJ",
        -22.9068,
        -43.1729,
        aliases=("Centro de Tecnologia Mineral",),
        domains=("cetem.gov.br",),
    ),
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

KEYWORD_SYNONYMS: dict[str, tuple[str, ...]] = {
    "transição energética": (
        "energia limpa",
        "energias renováveis",
        "energia renovável",
        "transicao energetica",
    ),
    "descarbonização": (
        "baixo carbono",
        "carbono neutro",
        "neutralidade de carbono",
        "redução de emissões",
        "captura de carbono",
        "CO2",
        "CCUS",
        "descarbonizacao",
    ),
    "hidrogênio": (
        "hidrogênio verde",
        "hidrogenio",
        "hidrogenio verde",
        "H2",
    ),
    "biomassa": (
        "bioenergia",
        "biocombustíveis",
        "biocombustiveis",
        "etanol",
        "biogás",
        "biogas",
    ),
    "mineração": (
        "mineracao",
        "mineração sustentável",
        "mineracao sustentavel",
        "recursos minerais",
        "minerais críticos",
        "minerais criticos",
        "tecnologia mineral",
    ),
    "siderurgia": (
        "aço verde",
        "aco verde",
        "metalurgia",
        "ferro gusa",
        "redução direta",
        "reducao direta",
    ),
    "eficiência energética": (
        "eficiencia energetica",
        "uso eficiente de energia",
        "conservação de energia",
        "conservacao de energia",
    ),
    "energia": (
        "energia elétrica",
        "energia eletrica",
        "sistemas energéticos",
        "sistemas energeticos",
    ),
    "indústria": (
        "industria",
        "processos industriais",
        "indústria sustentável",
        "industria sustentavel",
    ),
}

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
