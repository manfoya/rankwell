"""Tests unitaires du filtre de Bloom."""

from __future__ import annotations

from math import ceil
from math import log as ln

from engine.crawler.bloom import BloomFilter


def test_bloom_filter_has_no_false_negatives() -> None:
    """Un élément ajouté doit toujours être retrouvé."""
    # Ajouter plusieurs éléments et vérifier que might_contain retourne True.
    # Vérifier qu'un élément jamais ajouté retourne False (ou un faux positif).
    bloom = BloomFilter(expected_items=1_000, false_positive_rate=0.01)

    assert bloom.might_contain("https://jamais-vu.bj") is False
    items = [f"https://example.bj/page/{i}" for i in range(1_000)]

    for item in items:
        bloom.add(item)

    assert all(bloom.might_contain(item) for item in items)


def test_bloom_filter_uses_expected_parameters() -> None:
    """La taille m et le nombre de hachages k doivent suivre les formules."""
    # Vérifier m et k pour n et p connus.
    n = 1_000
    p = 0.01
    bloom = BloomFilter(expected_items=n, false_positive_rate=p)

    expected_m = ceil(-(n * ln(p)) / (ln(2) ** 2))
    expected_k = max(1, round((expected_m / n) * ln(2)))

    assert bloom.m == expected_m == 9_586
    assert bloom.k == expected_k == 7
    assert len(bloom.table_bits) == (bloom.m + 7) // 8


def test_bloom_filter_false_positive_rate_stays_near_target() -> None:
    """Le taux de faux positifs doit rester proche de la cible."""
    n = 10_000
    bloom = BloomFilter(expected_items=n, false_positive_rate=0.01)

    for i in range(n):
        bloom.add(f"https://example.bj/page/{i}")

    false_positives = sum(
        bloom.might_contain(f"https://absent.bj/page/{i}") for i in range(n)
    )

    assert false_positives / n < 0.02
