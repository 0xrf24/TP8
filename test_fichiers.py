"""Tests de l'exercice 1."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from fichiers_temporaires import (
    IgnorerErreur,
    TempFileWriter,
    base_de_donnees,
    ecrire_plusieurs,
    temp_file,
)


class TestFichiers(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.dossier = Path(dossier.name)
        silence = redirect_stdout(io.StringIO())
        silence.__enter__()
        self.addCleanup(silence.__exit__, None, None, None)

    def test_suppression_meme_en_cas_d_erreur(self):
        chemin = self.dossier / "temp.txt"
        for gestionnaire in (TempFileWriter, temp_file):
            with self.subTest(gestionnaire=gestionnaire.__name__):
                with self.assertRaises(RuntimeError):
                    with gestionnaire(chemin) as f:
                        self.assertTrue(chemin.exists())
                        raise RuntimeError("panne")
                self.assertTrue(f.closed)
                self.assertFalse(chemin.exists())

    def test_plusieurs_fichiers_fermes(self):
        chemins = [self.dossier / nom for nom in ("a.txt", "b.txt", "c.txt")]
        fichiers = ecrire_plusieurs(chemins)
        self.assertTrue(all(f.closed for f in fichiers))
        self.assertEqual(chemins[2].read_text(encoding="utf-8"), "test\n")

    def test_base_annule_en_cas_d_erreur(self):
        chemin = self.dossier / "base.db"
        with base_de_donnees(chemin) as db:
            db.execute("CREATE TABLE t (x INTEGER)")
        with self.assertRaises(RuntimeError):
            with base_de_donnees(chemin) as db:
                db.execute("INSERT INTO t VALUES (1)")
                raise RuntimeError("panne")
        with base_de_donnees(chemin) as db:
            self.assertEqual(db.execute("SELECT * FROM t").fetchall(), [])

    def test_reprise_sur_exception(self):
        with IgnorerErreur(ValueError) as reprise:
            raise ValueError("x")
        self.assertIsInstance(reprise.erreur, ValueError)
        with self.assertRaises(KeyError):
            with IgnorerErreur(ValueError):
                raise KeyError("y")


if __name__ == "__main__":
    unittest.main()
