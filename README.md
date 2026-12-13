# TP 8 — Gestionnaires de contexte en Python

Gestion fiable des ressources avec `__enter__`, `__exit__` et le module `contextlib`.

## Sommaire

- [Objectifs](#objectifs)
- [Étapes réalisées](#étapes-réalisées)
- [Installation](#installation)
- [Contenu du dépôt](#contenu-du-dépôt)
- [Principe d'un gestionnaire de contexte](#principe-dun-gestionnaire-de-contexte)
- [Exercice 1](#exercice-1--fichiers-temporaires)
- [Exercice 2](#exercice-2--connexion-et-journal)
- [Exercice 3](#exercice-3--traitement-par-lots)
- [Tests](#tests)
- [Captures d'exécution](#captures-dexécution)

## Objectifs

- Implémenter `__enter__` et `__exit__`.
- Utiliser `contextlib.contextmanager` et `contextlib.ExitStack`.
- Garantir la libération des ressources, même en cas d'exception.

## Étapes réalisées

| Étape | Demande de l'énoncé | Code | Test |
|-------|---------------------|------|------|
| 1.1 | `__enter__` et `__exit__` | `TempFileWriter` | `test_suppression_meme_en_cas_d_erreur` |
| 1.2 | `contextlib.contextmanager` | `temp_file` | `test_suppression_meme_en_cas_d_erreur` |
| 1.3 | Plusieurs fichiers avec `ExitStack` | `ecrire_plusieurs` | `test_plusieurs_fichiers_fermes`, `test_ouverture_partielle` |
| 2.1 | Connexion et déconnexion | `ConnectionManager` | `test_etat_dans_le_bloc` |
| 2.2 | Log et connexion avec `ExitStack` | `executer_tache` | `test_tache_reussie`, `test_log_complete_sans_ecraser` |
| 2.3 | Simulation d'erreur | `executer_tache(erreur=...)` | `test_deconnexion_en_cas_d_erreur` |
| 3.1 | Lecture du CSV et traitement | `BatchProcessor.traiter` | `test_traitement`, `test_ligne_invalide_ignoree` |
| 3.2 | Journal des débuts et fins | `Journal` | `test_traitement` |
| 3.3 | Fermeture garantie | `BatchProcessor.__exit__` | `test_fermeture_en_cas_d_erreur` |
| 3.4 | Erreurs de lecture et d'écriture | `LectureError`, `EcritureError` | `test_csv_illisible`, `test_ecriture_du_journal_impossible` |

## Installation

Il faut Python **3.8 ou supérieur**, sans bibliothèque externe.

```bash
git clone https://github.com/0xrf24/TP8.git
cd TP8
python fichiers_temporaires.py
python connexion.py
python batch_processor.py
```

Les commandes se lancent depuis la racine du dépôt.

## Contenu du dépôt

| Fichier | Rôle |
|---------|------|
| `fichiers_temporaires.py` | Exercice 1 |
| `connexion.py` | Exercice 2 |
| `batch_processor.py` | Exercice 3 |
| `operations.csv` | Données d'exemple de l'exercice 3 |
| `test_fichiers.py`, `test_connexion.py`, `test_batch.py` | Tests unitaires |
| `test_complements.py` | Erreurs d'écriture, cas limites et scripts principaux |
| `captures/` | Captures d'exécution |

## Principe d'un gestionnaire de contexte

```text
with Ressource() as r:     1. __enter__() acquiert la ressource
    utiliser(r)            2. le bloc s'exécute
                           3. __exit__() libère la ressource, avec ou sans erreur
```

`__exit__(exc_type, exc_value, traceback)` reçoit `None` trois fois quand tout va bien.
S'il retourne `True`, l'exception est absorbée. S'il retourne `False`, elle est propagée.
Si `__enter__` échoue, `__exit__` n'est pas appelé.

## Exercice 1 — Fichiers temporaires

| Élément | Rôle |
|---------|------|
| `TempFileWriter` | Partie 1 : crée le fichier, puis le supprime à la sortie |
| `temp_file` | Partie 2 : même comportement avec un générateur ; le `finally` assure le nettoyage |
| `ecrire_plusieurs` | Partie 3 : ouvre plusieurs fichiers avec `ExitStack` |
| `base_de_donnees` | Extension : transaction SQLite validée ou annulée, puis connexion fermée |
| `IgnorerErreur` | Extension : absorbe les types d'erreurs choisis et mémorise l'erreur |

```python
with TempFileWriter() as f:
    f.write("Contenu temporaire\n")
# ici, temp.txt est fermé et supprimé

with IgnorerErreur(ValueError) as reprise:
    int("abc")
print(reprise.erreur)  # le programme continue
```

## Exercice 2 — Connexion et journal

| Élément | Rôle |
|---------|------|
| `LoggerMixin` | Messages horodatés |
| `ConnectionManager` | Connexion à l'entrée, déconnexion à la sortie |
| `executer_tache` | Ouvre `log.txt` et la connexion dans un même `ExitStack` |
| `connexions_paralleles` | Extension : une connexion par fil d'exécution |

`ExitStack` ferme les ressources dans l'ordre inverse de leur ouverture :

```text
ouverture : log.txt  ->  connexion
fermeture : connexion  ->  log.txt
```

```python
try:
    executer_tache("Base Y", erreur=RuntimeError("Erreur de traitement"))
except RuntimeError:
    print("Les deux ressources ont été fermées.")
```

## Exercice 3 — Traitement par lots

Chaque ligne du CSV a la forme `operation;valeur`.

| Opération | Entrée | Résultat |
|-----------|--------|----------|
| `majuscules` | `bonjour` | `BONJOUR` |
| `minuscules` | `PYTHON` | `python` |
| `inverser` | `contexte` | `etxetnoc` |

```python
with BatchProcessor("operations.csv", "journal.log") as lot:
    resultats = lot.traiter()
```

`journal.log` reçoit le début et la fin du lot, puis le début et la fin de chaque ligne.

| Situation | Comportement |
|-----------|--------------|
| CSV absent ou inaccessible | `LectureError`, erreur journalisée, journal fermé |
| CSV illisible (mauvais encodage) | `LectureError`, les deux fichiers sont fermés |
| Journal inaccessible | `EcritureError` |
| Ligne invalide ou opération inconnue | Ligne journalisée comme ignorée, le lot continue |
| Ligne vide | Ignorée sans message |
| Exception dans le bloc `with` | « FIN du lot en erreur », fichiers fermés, exception propagée |

`LectureError` et `EcritureError` héritent de `BatchError`.

## Tests

```bash
python -m unittest -v
```

| Fichier | Ce qui est vérifié |
|---------|--------------------|
| `test_fichiers.py` | Suppression après erreur, fermeture multiple, annulation SQLite, reprise sur exception |
| `test_connexion.py` | État de la connexion, déconnexion après erreur, journal, connexions parallèles |
| `test_batch.py` | Traitement, lignes invalides, CSV absent ou illisible, journal inaccessible, fermeture après erreur |
| `test_complements.py` | Écriture impossible, liste vide, ouverture partielle, ajout au log, exécution des trois scripts |

### Couverture

Mesurée avec `coverage`, un outil de développement qui n'est pas nécessaire pour exécuter le projet :

```bash
pip install coverage
python -m coverage run --branch -m unittest
python -m coverage report -m --omit="test_*"
```

| Fichier | Lignes et branches couvertes |
|---------|------------------------------|
| `batch_processor.py` | 100 % |
| `connexion.py` | 100 % |
| `fichiers_temporaires.py` | 100 % |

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
