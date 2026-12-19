"""Mesure les performances et le taux de faux positifs du filtre de Bloom.

Ce script n'est pas un test unitaire : il produit des mesures qui dépendent de
la machine. Ce benchmark vérifie le
comportement statistique et les performances sur un grand volume.

Exemple :
    uv run python scripts/benchmark_bloom.py
    uv run python scripts/benchmark_bloom.py --count 100000
"""

from __future__ import annotations

import argparse
import sys
from time import perf_counter

from engine.crawler.bloom import BloomFilter


def format_bytes(size: int) -> str:
    """Convertit un nombre d'octets en unité lisible."""
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} Mio"
    if size >= 1024:
        return f"{size / 1024:.1f} Kio"
    return f"{size} octets"


def estimate_set_bytes(items: list[str]) -> int:
    """Estime la mémoire d'un set Python et des chaînes qu'il référence."""
    return sys.getsizeof(set(items)) + sum(sys.getsizeof(item) for item in items)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--count",
        type=int,
        default=100_000,
        help="Nombre d'URL à ajouter au filtre (défaut : 100 000).",
    )
    parser.add_argument(
        "--false-positive-rate",
        type=float,
        default=0.01,
        help="Taux de faux positifs visé, entre 0 et 1 (défaut : 0.01).",
    )
    args = parser.parse_args()

    if args.count <= 0:
        parser.error("--count doit être strictement positif")
    if not 0 < args.false_positive_rate < 1:
        parser.error("--false-positive-rate doit être dans ]0, 1[")

    urls = [f"https://example.bj/page/{i}" for i in range(args.count)]
    absent_urls = [f"https://absent.bj/page/{i}" for i in range(args.count)]

    bloom = BloomFilter(args.count, args.false_positive_rate)

    start = perf_counter()
    for url in urls:
        bloom.add(url)
    add_seconds = perf_counter() - start

    start = perf_counter()
    false_positives = sum(bloom.might_contain(url) for url in absent_urls)
    lookup_seconds = perf_counter() - start

    bloom_bytes = sys.getsizeof(bloom) + sys.getsizeof(bloom.table_bits)
    set_bytes = estimate_set_bytes(urls)
    false_positive_rate = false_positives / args.count

    print("Filtre de Bloom")
    print(f"  éléments ajoutés      : {args.count:,}")
    print(f"  taux visé             : {args.false_positive_rate:.2%}")
    print(f"  taille m              : {bloom.m:,} bits")
    print(f"  hachages k            : {bloom.k}")
    print(f"  mémoire filtre        : {format_bytes(bloom_bytes)}")
    print(f"  mémoire set Python    : {format_bytes(set_bytes)}")
    print(f"  faux positifs         : {false_positives:,} / {args.count:,}")
    print(f"  taux de faux positifs : {false_positive_rate:.2%}")
    print(f"  ajouts                : {args.count / add_seconds:,.0f} URL/s")
    print(f"  recherches            : {args.count / lookup_seconds:,.0f} URL/s")


if __name__ == "__main__":
    main()
