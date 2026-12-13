"""Exercice 1 : gestionnaires de contexte pour les fichiers et les connexions."""
import sqlite3
from contextlib import ExitStack, contextmanager
from datetime import datetime
from pathlib import Path


def journaliser(message):
    """Affiche un message précédé de la date et de l'heure."""
    print(f"[{datetime.now()}] {message}")


# Partie 1 : gestion manuelle avec __enter__ et __exit__
class TempFileWriter:
    """Fichier temporaire supprimé à la sortie du bloc with."""

    def __init__(self, chemin="temp.txt"):
        """Mémorise la configuration, sans rien ouvrir."""
        self.filepath = Path(chemin)

    def __enter__(self):
        """Acquiert la ressource et la retourne au bloc with."""
        self.f = self.filepath.open("w", encoding="utf-8")
        journaliser(f"Ouverture de {self.filepath.name}")
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Libère la ressource ; la valeur retournée décide si l'erreur est absorbée."""
        self.f.close()
        self.filepath.unlink(missing_ok=True)
        journaliser(f"Fermeture et suppression de {self.filepath.name}")
        return False  # l'exception éventuelle est propagée


# Partie 2 : la même chose avec contextlib.contextmanager
@contextmanager
def temp_file(chemin="temp.txt"):
    """Version générateur de TempFileWriter."""
    path = Path(chemin)
    f = path.open("w", encoding="utf-8")
    try:
        yield f
    finally:
        f.close()
        path.unlink(missing_ok=True)


# Partie 3 : plusieurs ressources avec ExitStack
def ecrire_plusieurs(paths, texte="test\n"):
    """Écrit dans plusieurs fichiers, tous fermés même en cas d'erreur."""
    with ExitStack() as stack:
        files = [
            stack.enter_context(open(p, "w", encoding="utf-8")) for p in paths
        ]
        for f in files:
            f.write(texte)
    return files


# Extension : connexion à une base de données
@contextmanager
def base_de_donnees(chemin=":memory:"):
    """Valide la transaction en cas de succès, l'annule en cas d'erreur."""
    connexion = sqlite3.connect(chemin)
    try:
        with connexion:
            yield connexion
    finally:
        connexion.close()


# Extension : reprise sur exception
class IgnorerErreur:
    """Absorbe les exceptions des types donnés et les mémorise."""

    def __init__(self, *types):
        """Mémorise la configuration, sans rien ouvrir."""
        self.types = types
        self.erreur = None

    def __enter__(self):
        """Acquiert la ressource et la retourne au bloc with."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Libère la ressource ; la valeur retournée décide si l'erreur est absorbée."""
        if exc_type and issubclass(exc_type, self.types):
            self.erreur = exc_val
            journaliser(f"Erreur ignorée : {exc_val}")
            return True
        return False


if __name__ == "__main__":
    with TempFileWriter() as f:
        f.write("Contenu temporaire\n")

    with temp_file() as f:
        f.write("Autre test\n")

    ecrire_plusieurs(["a.txt", "b.txt", "c.txt"])
    journaliser("a.txt, b.txt et c.txt écrits puis fermés")

    with IgnorerErreur(ValueError):
        raise ValueError("valeur incorrecte")
    journaliser("Le programme continue")
