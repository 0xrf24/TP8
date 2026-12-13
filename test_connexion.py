"""Tests de l'exercice 2."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from connexion import ConnectionManager, connexions_paralleles, executer_tache


class TestConnexion(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.log = Path(dossier.name) / "log.txt"
        self.sortie = io.StringIO()
        capture = redirect_stdout(self.sortie)
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def test_tache_reussie(self):
        conn = executer_tache("Serveur X", self.log)
        self.assertFalse(conn.connecte)
        self.assertIn("Tâche effectuée", self.log.read_text(encoding="utf-8"))

    def test_deconnexion_en_cas_d_erreur(self):
        with self.assertRaises(RuntimeError):
            executer_tache("Base Y", self.log, RuntimeError("panne"))
        self.assertIn("Déconnexion de Base Y", self.sortie.getvalue())
        self.assertIn("RuntimeError", self.sortie.getvalue())
        self.assertIn("Échec", self.log.read_text(encoding="utf-8"))

    def test_etat_dans_le_bloc(self):
        with ConnectionManager("S") as conn:
            self.assertTrue(conn.connecte)
        self.assertFalse(conn.connecte)

    def test_connexions_paralleles(self):
        self.assertEqual(connexions_paralleles(["A", "B"]), ["A", "B"])


if __name__ == "__main__":
    unittest.main()
