"""Exercice 3 : traitement par lots d'un CSV avec journalisation.

Format d'une ligne : operation;valeur
Opérations : majuscules, minuscules, inverser.
"""
import csv
from datetime import datetime

OPERATIONS = {
    "majuscules": str.upper,
    "minuscules": str.lower,
    "inverser": lambda texte: texte[::-1],
}


class BatchError(Exception):
    """Erreur de base du traitement par lots."""


class LectureError(BatchError):
    """Le fichier CSV ne peut pas être lu."""


class EcritureError(BatchError):
    """Le journal ne peut pas être écrit."""


class Journal:
    """Gestionnaire de contexte du fichier journal."""

    def __init__(self, chemin):
        """Mémorise les chemins, sans ouvrir de fichier."""
        self.chemin = chemin
        self.fichier = None

    def __enter__(self):
        """Ouvre les fichiers et retourne le gestionnaire."""
        try:
            self.fichier = open(self.chemin, "a", encoding="utf-8")
        except OSError as erreur:
            raise EcritureError(f"Journal inaccessible : {erreur}") from erreur
        return self

    def ecrire(self, message):
        """Ajoute une ligne horodatée au journal."""
        try:
            self.fichier.write(f"[{datetime.now()}] {message}\n")
            self.fichier.flush()
        except OSError as erreur:
            raise EcritureError(f"Écriture impossible : {erreur}") from erreur

    def __exit__(self, exc_type, exc_value, traceback):
        """Ferme les fichiers sans absorber l'erreur."""
        self.fichier.close()
        return False


class BatchProcessor:
    """Ouvre le CSV et le journal, puis garantit leur fermeture."""

    def __init__(self, chemin_csv, chemin_journal="journal.log"):
        """Mémorise les chemins, sans ouvrir de fichier."""
        self.chemin_csv = chemin_csv
        self.journal = Journal(chemin_journal)
        self.fichier = None

    def __enter__(self):
        """Ouvre les fichiers et retourne le gestionnaire."""
        self.journal.__enter__()
        try:
            self.fichier = open(self.chemin_csv, encoding="utf-8", newline="")
            self.journal.ecrire(f"DÉBUT du lot {self.chemin_csv}")
        except OSError as erreur:
            # __exit__ n'est pas appelé si __enter__ échoue : on ferme ici.
            try:
                self.journal.ecrire(f"ERREUR ouverture : {erreur}")
            finally:
                self.journal.__exit__(None, None, None)
            raise LectureError(f"CSV inaccessible : {erreur}") from erreur
        except BatchError:
            self.fichier.close()
            self.journal.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Ferme les fichiers sans absorber l'erreur."""
        try:
            self.fichier.close()
            if exc_type:
                self.journal.ecrire(
                    f"FIN du lot en erreur : {exc_type.__name__} : {exc_value}"
                )
            else:
                self.journal.ecrire("FIN du lot")
        finally:
            self.journal.__exit__(exc_type, exc_value, traceback)
        return False

    def _lignes(self):
        """Produit les lignes non vides avec leur numéro."""
        lecteur = csv.reader(self.fichier, delimiter=";")
        try:
            for champs in lecteur:
                if champs:
                    yield lecteur.line_num, champs
        except (OSError, UnicodeDecodeError, csv.Error) as erreur:
            raise LectureError(f"Lecture impossible : {erreur}") from erreur

    def traiter(self):
        """Traite chaque ligne. Une ligne invalide est journalisée et ignorée."""
        resultats = []
        for numero, champs in self._lignes():
            self.journal.ecrire(f"Début ligne {numero}")
            if len(champs) != 2 or champs[0].strip() not in OPERATIONS:
                self.journal.ecrire(f"Fin ligne {numero} : ignorée (invalide)")
                continue
            operation, valeur = champs[0].strip(), champs[1]
            resultat = OPERATIONS[operation](valeur)
            resultats.append(resultat)
            print(f"Ligne {numero} : {operation}({valeur}) -> {resultat}")
            self.journal.ecrire(f"Fin ligne {numero} : succès")
        return resultats


if __name__ == "__main__":
    try:
        with BatchProcessor("operations.csv") as lot:
            lot.traiter()
    except BatchError as erreur:
        print("Erreur:", erreur)
