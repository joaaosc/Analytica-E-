# PID Data Collection MVP

MVP simples para coletar dados estruturados sobre universidades, laboratórios,
grupos de pesquisa e institutos relacionados à transição energética, mineração,
indústria e descarbonização.

## Estrutura

```text
.
├── main.py
├── requirements.txt
├── scrapers
│   ├── __init__.py
│   ├── ddgs_runner.py
│   ├── page.py
│   └── search.py
├── processors
│   ├── __init__.py
│   ├── config.py
│   ├── dataset.py
│   └── text.py
└── output
    ├── research_centers.csv
    └── research_centers.geojson
```

## Instalar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Executar

```bash
python main.py
```

Execução mais rápida, usando apenas título e snippet dos resultados de busca:

```bash
python main.py --no-fetch-pages
```

Se o backend DuckDuckGo do `ddgs` estiver instável, use o backend automático
do pacote, que já é o padrão:

```bash
python main.py --ddgs-backend auto
```

Para pular o `ddgs` e usar diretamente o fallback HTML leve do DuckDuckGo:

```bash
python main.py --no-ddgs
```

Reduzir ou ampliar volume coletado:

```bash
python main.py --max-results-per-query 5
```

## Saídas

O script gera:

```text
output/research_centers.csv
output/research_centers.geojson
```

O GeoJSON usa pontos baseados em uma lista estática de cidades conhecidas. Se
nenhuma cidade for detectada no texto, o script usa a localização da instituição
seed como fallback territorial.

## Escopo do MVP

- Usa `requests`, `beautifulsoup4`, `pandas` e `ddgs`.
- Divide a busca em duas variantes simples: `laboratório` e `"grupo de pesquisa"`.
- Usa `ddgs` em subprocesso para evitar que falhas nativas derrubem o pipeline.
- Usa fallback HTTP leve no DuckDuckGo HTML quando o `ddgs` falha.
- Não usa LLM, embeddings, Selenium, Playwright ou crawler complexo.
- Evita duplicatas por URL.
- Trata erros de busca e fetch sem interromper a coleta completa.
- Mantém seeds, keywords e coordenadas em `processors/config.py`.
