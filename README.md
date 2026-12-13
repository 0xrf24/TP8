# TP 8 — Gestionnaires de contexte en Python

Gestion fiable des ressources avec `__enter__`, `__exit__` et le module `contextlib`.

## Prérequis

Python **3.8 ou supérieur**. Aucune bibliothèque externe.

## Contenu

| Fichier | Rôle |
|---------|------|
| `fichiers_temporaires.py` | Exercice 1 : `TempFileWriter`, `temp_file`, `ExitStack` |
| `connexion.py` | Exercice 2 : `ConnectionManager` et fichier de log |
| `batch_processor.py` | Exercice 3 : `BatchProcessor` |
| `operations.csv` | Exemple d'opérations (`operation;valeur`) |
| `test_*.py` | Tests unitaires |
| `captures/` | Captures d'exécution |

## Utilisation

```bash
python fichiers_temporaires.py
python connexion.py
python batch_processor.py
```

## Tests

```bash
python -m unittest -v
```

## Extensions réalisées

- Logs automatiques d'ouverture et de fermeture.
- Connexion à une base SQLite avec annulation en cas d'erreur.
- Reprise sur exception avec `IgnorerErreur`.
- `LoggerMixin` avec horodatage et connexions en parallèle.

## Choix de conception

- `__exit__` retourne `False` pour ne pas masquer les erreurs, sauf dans `IgnorerErreur`.
- Si `BatchProcessor.__enter__` échoue, `__exit__` n'est pas appelé : le journal est fermé sur place.
- Une ligne CSV invalide est journalisée et ignorée ; une erreur de lecture arrête le lot.

## Captures d'exécution

Images générées à partir de la sortie réelle des commandes.

### Exercice 1
![Exercice 1](captures/exercice1.png)

### Exercice 2
![Exercice 2](captures/exercice2.png)

### Exercice 3
![Exercice 3](captures/exercice3.png)

### Tests unitaires
![Tests](captures/tests.png)
