"""Subprocess entrypoint for DDGS searches.

Keeping DDGS in a child process protects the main MVP pipeline from native
panics in DDGS dependencies, while still using DDGS as the primary search path.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one DDGS text search.")
    parser.add_argument("--query", required=True)
    parser.add_argument("--region", default="br-pt")
    parser.add_argument("--backend", default="duckduckgo")
    parser.add_argument("--max-results", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=20)
    return parser.parse_args()


def run_search(args: argparse.Namespace) -> list[dict[str, Any]]:
    try:
        from ddgs import DDGS
    except ImportError as exc:
        raise RuntimeError(
            "Pacote 'ddgs' nao instalado. Execute: pip install -r requirements.txt"
        ) from exc

    client = DDGS(timeout=args.timeout)
    try:
        return list(
            client.text(
                args.query,
                region=args.region,
                safesearch="moderate",
                max_results=args.max_results,
                backend=args.backend,
            )
            or []
        )
    except TypeError:
        # Compatibility fallback for older DDGS signatures.
        return list(
            client.text(
                args.query,
                region=args.region,
                safesearch="moderate",
                max_results=args.max_results,
            )
            or []
        )


def main() -> None:
    args = parse_args()
    try:
        results = run_search(args)
    except Exception as exc:  # noqa: BLE001 - this process is an isolation boundary.
        message = f"{type(exc).__name__}: {exc}"
        if "No results found" in message:
            print("[]")
            return
        print(message, file=sys.stderr)
        raise SystemExit(1) from exc

    print(json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
