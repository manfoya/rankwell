# RankWell

> Un moteur de recherche construit de zéro : crawler, index inversé, PageRank
> Python/C++, BM25 et interface web.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![C++](https://img.shields.io/badge/C%2B%2B-20-00599C?logo=cplusplus&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

RankWell est un projet pédagogique qui reconstruit les briques d'un moteur de
recherche, sans masquer la complexité derrière une bibliothèque toute faite :
collecte de pages, déduplication, stockage relationnel, indexation, calcul de
l'autorité des pages et classement des résultats.

## État du projet

Le projet est en construction. La première brique, le **filtre de Bloom**, est
implémentée et testée.

- [x] Étape 1 — Filtre de Bloom
- [ ] Étape 2 — File d'attente des URL
- [ ] Étape 3 — Normalisation des URL
- [ ] Étape 4 — Tokenizer
- [ ] Étape 5 — Parsing HTML
- [ ] Étape 6 — Schéma PostgreSQL
- [ ] Étapes 7 à 18 — Stockage, crawler, index, PageRank, BM25 et interface web
- [ ] Étapes 19 à 26 — Analyses, benchmarks et accélération C++

La feuille de route complète, avec les critères de validation de chaque étape,
est disponible dans [`docs/roadmap.md`](docs/roadmap.md).

## Architecture cible

```mermaid
flowchart LR
    A[URLs de départ] --> B[Crawler<br/>Bloom + frontière]
    B --> C[(PostgreSQL<br/>pages / links / index)]
    C --> D[Index inversé<br/>Tokenizer]
    C --> E[Graphe CSR<br/>PageRank Python / C++]
    D --> F[Ranker<br/>BM25 + PageRank]
    E --> F
    F --> G[Interface Flask]
```

## Ce que le projet couvrira

- **Crawler poli** : `robots.txt`, délai par domaine, User-Agent identifiable.
- **Déduplication** : filtre de Bloom pour les URL et les contenus déjà vus.
- **Stockage** : PostgreSQL pour les pages, les liens et l'index inversé.
- **Indexation** : tokenizer français, index inversé, fréquences de termes.
- **PageRank** : implémentation Python, comparaison avec NetworkX, puis version
  C++ parallèle.
- **Recherche** : BM25, fusion avec le PageRank et paramètre de pondération.
- **Interface** : Flask, rendu côté serveur, sans JavaScript.
- **Mesures** : benchmarks de qualité, de mémoire et de temps d'exécution.

## Prérequis

- Python **3.11+** — le projet est épinglé sur Python 3.13 via
  `.python-version`.
- [uv](https://docs.astral.sh/uv/) pour l'environnement et les dépendances.
- Docker et Docker Compose pour PostgreSQL.
- CMake 3.20+ et un compilateur C++20 pour la partie C++.

Les dépendances sont gérées par `pyproject.toml` et `uv.lock`. Il n'y a pas de
`requirements.txt` à maintenir.

## Démarrage rapide

```bash
cp .env.example .env
make sync          # uv sync --extra dev
make test          # tests unitaires
make lint          # vérification du style
```

Les bases PostgreSQL peuvent être démarrées avec :

```bash
make up            # db_main, db_shard_1 et db_shard_2
make psql          # ouvre psql sur la base principale
```

> Les scripts `sql/*.sql` sont encore en cours d'écriture. PostgreSQL ne les
> exécute qu'à la création initiale des volumes ; après une modification du
> schéma, utiliser `make reset` puis `make up` en local.

## Tests et mesures

### Tests unitaires

`pytest` vérifie la **correction** du code : absence de faux négatifs, formules
de dimensionnement, taux de faux positifs raisonnable, etc.

```bash
make test
# ou
uv run pytest tests/test_bloom.py -q
```

### Benchmark du filtre de Bloom

Le benchmark est séparé des tests unitaires, car les temps d'exécution varient
selon la machine. Il mesure le taux de faux positifs, la mémoire et le débit :

```bash
make bench-bloom
# ou
uv run python scripts/benchmark_bloom.py --count 100000
```

Exemple de sortie sur une machine locale, avec 100 000 URL et une cible de 1 % :

```text
Filtre de Bloom
  éléments ajoutés      : 100,000
  taux visé             : 1.00%
  taille m              : 958,506 bits
  hachages k            : 7
  mémoire filtre        : 117.1 Kio
  mémoire set Python    : 10.67 Mio
  faux positifs         : 989 / 100,000
  taux de faux positifs : 0.99%
  ajouts                : 52,424 URL/s
  recherches            : 65,270 URL/s
```

Le débit dépend du processeur. En revanche, la mémoire et le taux de faux
positifs sont les deux résultats importants à suivre : le filtre doit rester
autour de la cible `p`, avec beaucoup moins de mémoire qu'un `set` Python.

## Commandes utiles

| Commande | Rôle |
|---|---|
| `make help` | Liste les cibles disponibles |
| `make sync` | Installe les dépendances avec `uv` |
| `make test` | Lance `pytest` |
| `make lint` | Lance `ruff check` |
| `make fmt` | Formate le code Python |
| `make bench-bloom` | Mesure les performances du filtre de Bloom |
| `make up` | Démarre les bases PostgreSQL |
| `make down` | Arrête les bases |
| `make reset` | Arrête les bases et supprime leurs volumes |
| `make psql` | Ouvre `psql` sur la base principale |
| `make build-cpp` | Compile l'accélérateur C++ |
| `make crawl` | Lance le crawler |
| `make index` | Construit l'index inversé |
| `make pagerank` | Calcule le PageRank |
| `make run-web` | Lance l'interface Flask |
| `make clean` | Supprime les artefacts locaux |

Les commandes `crawl`, `index`, `pagerank` et `run-web` correspondent à des
étapes encore à implémenter.

## Structure

```text
rankwell/
├── docs/               # documentation, dont la roadmap
├── sql/                # schéma et index PostgreSQL
├── src/engine/         # code Python du moteur
│   ├── crawler/        # Bloom, frontière, fetcher, parser, worker
│   ├── db/             # connexions, routage et requêtes SQL
│   ├── indexer/        # tokenizer et index inversé
│   ├── graph/          # CSR, PageRank Python et pont C++
│   ├── search/         # BM25 et fusion avec PageRank
│   └── web/            # interface Flask
├── cpp/                # PageRank parallèle en C++
├── scripts/            # CLI et benchmarks
├── tests/              # tests unitaires et d'intégration
└── data/               # exports générés (ignoré par git)
```

## Configuration

Toutes les valeurs sont centralisées dans `src/engine/config.py` et lues depuis
l'environnement. Les variables disponibles sont documentées dans
`.env.example` : connexion PostgreSQL, User-Agent du crawler, paramètres de
PageRank, poids BM25 et dossier de données.

## Feuille de route

La roadmap détaillée est dans [`docs/roadmap.md`](docs/roadmap.md). Elle suit
une progression volontairement incrémentale :

1. briques algorithmiques sans réseau ni base de données ;
2. stockage et premier crawl complet ;
3. index, PageRank, recherche et interface web ;
4. analyses, benchmarks, sharding et accélération C++.

Chaque étape possède sa propre validation afin de pouvoir être présentée et
commitée séparément.

## Licence

MIT.
