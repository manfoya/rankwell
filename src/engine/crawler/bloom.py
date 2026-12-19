"""Filtre de Bloom maison.

Structure probabiliste permettant de savoir si un élément a
"probablement déjà été vu", sans jamais produire de faux négatifs.
"""

from __future__ import annotations

from hashlib import sha256
from math import ceil
from math import log as ln


class BloomFilter:
    """Filtre de Bloom fait maison avec un tableau de bits et k fonctions de hachage."""

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01) -> None:
        """Prépare un filtre dimensionné pour un nombre d'éléments attendu.

        Args:
            expected_items: Nombre ``n`` d'éléments qui seront ajoutés.
            false_positive_rate: Probabilité ``p`` de faux positif souhaitée.
        """
        if expected_items <= 0:
            raise ValueError("expected_items doit être strictement positif")
        if not 0 < false_positive_rate < 1:
            raise ValueError("false_positive_rate doit être dans ]0, 1[")

        # TODO: Calculer la taille optimale du tableau de bits :
        #       m = - (n * ln(p)) / (ln(2)^2)
        self.m = ceil(-(expected_items * ln(false_positive_rate)) / (ln(2) ** 2))
        # TODO: Calculer le nombre de fonctions de hachage :
        #       k = (m / n) * ln(2)
        self.k = max(1, round((self.m / expected_items) * ln(2)))
        # TODO: Initialiser un tableau de bits (par exemple bytearray) à zéro.
        self.table_bits = bytearray((self.m + 7) // 8)
        
    def _get_hash_positions(self, item: str) -> list[int]:
        """Génère les ``k`` positions de bits associées à ``item``.

        Args:
            item: Chaîne à hacher (URL, empreinte de contenu, etc.).

        Returns:
            Liste de ``k`` indices dans le tableau de bits.
        """
        # TODO: Combiner plusieurs hachages (par exemple hashlib) pour obtenir k positions.
        positions = []
        for i in range(self.k):
            url = item + str(i)
            empreinte =sha256(url.encode()).digest()
            entier = int.from_bytes(empreinte, byteorder="big")
            position = entier % self.m
            positions.append(position)
        return positions

    def add(self, item: str) -> None:
        """Ajoute ``item`` au filtre.

        Args:
            item: Chaîne à marquer comme vue.
        """
        # TODO: Mettre à 1 les k bits correspondant aux positions de 'item'.
        for position in self._get_hash_positions(item):
            self.table_bits[position // 8] |= 1 << (position % 8)

    def might_contain(self, item: str) -> bool:
        """Teste la présence probable de ``item``.

        Args:
            item: Chaîne à tester.

        Returns:
            ``True`` si tous les k bits sont à 1, sinon ``False``. Un ``False``
            est garanti : l'élément n'a jamais été ajouté.
        """
        # TODO: Retourner True si TOUS les k bits sont à 1, sinon False.
        positions = self._get_hash_positions(item)
        for p in positions:
            octet_cible = p // 8
            masque = 1 << (p % 8)
            if (self.table_bits[octet_cible] & masque) == 0:
                return False
        return True