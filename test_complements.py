"""Tests des erreurs d'écriture, des cas limites et des scripts principaux."""
import io
import os
import runpy
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from batch_processor import BatchProcessor, EcritureError, Journal
from connexion import executer_tache
from fichiers_temporaires import ecrire_plusieurs

RACINE = Path(__file__).resolve().parent


class BaseTest(unittest.TestCase):
    """Exécute chaque test dans un dossier temporaire, sans affichage."""

    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.dossier = Path(dossier.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.dossier)
        self.sortie = io.StringIO()
        capture = redirect_stdout(self.sortie)
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)


class TestErreursEcriture(BaseTest):
    def test_ecriture_du_journal_impossible(self):
        with Journal("journal.log") as journal:
            with mock.patch.object(
                journal.fichier, "write", side_effect=OSError("disque plein")
            ):
                with self.assertRaises(EcritureError):
                    journal.ecrire("message")

    def test_echec_au_debut_du_lot_ferme_les_fichiers(self):
        Path("ops.csv").write_text("majuscules;a\n", encoding="utf-8")
        lot = BatchProcessor("ops.csv", "journal.log")
        with mock.patch.object(
            lot.journal, "ecrire", side_effect=EcritureError("disque plein")
        ):
            with self.assertRaises(EcritureError):
                with lot:
                    pass
        self.assertTrue(lot.fichier.closed)
        self.assertTrue(lot.journal.fichier.closed)


class TestCasLimites(BaseTest):
    def test_liste_de_fichiers_vide(self):
        self.assertEqual(ecrire_plusieurs([]), [])

    def test_ouverture_partielle(self):
        ouverts = []
        vrai_open = open

        def suivre(*args, **kwargs):
            fichier = vrai_open(*args, **kwargs)
            ouverts.append(fichier)
            return fichier

        with mock.patch("builtins.open", suivre):
            with self.assertRaises(FileNotFoundError):
                ecrire_plusieurs(["a.txt", "absent/b.txt"])
        self.assertTrue(ouverts[0].closed)

    def test_log_complete_sans_ecraser(self):
        executer_tache("A", "log.txt")
        executer_tache("B", "log.txt")
        lignes = Path("log.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lignes), 2)


class TestScripts(BaseTest):
    def lancer(self, nom):
        runpy.run_path(str(RACINE / nom), run_name="__main__")
        return self.sortie.getvalue()

    def test_exercice_1(self):
        self.assertIn("Le programme continue", self.lancer("fichiers_temporaires.py"))
        self.assertFalse(Path("temp.txt").exists())

    def test_exercice_2(self):
        self.assertIn(
            "Les deux ressources ont été fermées.", self.lancer("connexion.py")
        )

    def test_exercice_3(self):
        shutil.copy(RACINE / "operations.csv", "operations.csv")
        self.assertIn("BONJOUR", self.lancer("batch_processor.py"))

    def test_exercice_3_sans_csv(self):
        self.assertIn("Erreur:", self.lancer("batch_processor.py"))


if __name__ == "__main__":
    unittest.main()
