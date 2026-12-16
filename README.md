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

La configuration est dans `pyproject.toml` (branches activées). Seuls les `Protocol`
sont exclus du rapport : ils ne contiennent que des signatures, sans logique à tester.
Résultat actuel : `futils.py` à 100 % en lignes et en branches.

## Tests de mutation

```bash
mutmut run
mutmut results      # liste les mutants survivants
mutmut show <nom>   # affiche le diff d'un mutant
```

Configuration dans `pyproject.toml` (`[tool.mutmut]`). Résultat actuel sur `futils.py` :
131 mutants, tous tués.

## Résultats et choix (atelier 2)

- **Tests** : 53 tests unitaires, un fichier par classe testée (`test_futils.py` pour
  `FileManager`, `test_fselector.py`, `test_fexplorer.py`). Les dépendances sont simulées
  (stubs pour `get_and_reset`, `listdir`, mocks pour `fs` et `ui`).
- **`FileManager`** : en cas d'erreur, le traitement s'arrête au premier échec et le
  compteur renvoyé est le nombre de fichiers traités avec succès (avant : 0). Une
  destination vide ou `None` pour `copy_files` et `move_files` est refusée via `ui.error`.
- **`FileExplorer`** : deux bugs révélés par les tests puis corrigés : `navigate`
  acceptait un index négatif, et `current_path` était modifié même quand `listdir`
  échouait (état désynchronisé).
- **Mutants survivants** : 4 au premier passage (assertions trop faibles dans les tests de
  `FileExplorer`), suivis par les issues #1 à #4 et éliminés ; 131 mutants sur 131 tués.
