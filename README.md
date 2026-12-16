# File Manager

Simple file manager console application initially generated for educational purposes on unit testing. The original class is not testable, so the goal is to refactor it to make it testable (see version history for more details). 

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Lancer les tests

```bash
python -m pytest -v
```

## Couverture (lignes et branches)

```bash
python -m pytest --cov --cov-report=term-missing
```

La configuration (branches activées, exclusions) est dans `pyproject.toml`.

## Tests de mutation

```bash
mutmut run
mutmut results      # liste les mutants survivants ("no tests" = code hors périmètre)
mutmut show <nom>   # affiche le diff d'un mutant
```

Configuration dans `pyproject.toml` (`[tool.mutmut]`). Résultat actuel sur `FileManager` :
51 mutants, tous tués, aucun survivant. Les mutants « no tests » concernent
`FileSelector` et `FileExplorer`, hors périmètre de l'atelier.
