"""Tests de l'exercice 3."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from batch_processor import BatchProcessor, EcritureError, LectureError


class TestBatchProcessor(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.dossier = Path(dossier.name)
        self.csv = self.dossier / "ops.csv"
        self.journal = self.dossier / "journal.log"

    def lire_journal(self):
        return self.journal.read_text(encoding="utf-8")

    def traiter(self, contenu):
        self.csv.write_bytes(contenu)
        with redirect_stdout(io.StringIO()):
            with BatchProcessor(self.csv, self.journal) as lot:
                resultats = lot.traiter()
        return lot, resultats

    def test_traitement(self):
        lot, resultats = self.traiter(b"majuscules;ab\ninverser;abc\n")
        self.assertEqual(resultats, ["AB", "cba"])
        self.assertTrue(lot.fichier.closed)
        self.assertTrue(lot.journal.fichier.closed)
        self.assertIn("FIN du lot", self.lire_journal())

    def test_ligne_invalide_ignoree(self):
        _, resultats = self.traiter(b"inconnue;x\n\nmajuscules\nminuscules;A\n")
        self.assertEqual(resultats, ["a"])
        self.assertIn("ignorée", self.lire_journal())

    def test_fermeture_en_cas_d_erreur(self):
        self.csv.write_text("", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            with BatchProcessor(self.csv, self.journal) as lot:
                raise RuntimeError("panne")
        self.assertTrue(lot.fichier.closed)
        self.assertTrue(lot.journal.fichier.closed)
        self.assertIn("FIN du lot en erreur", self.lire_journal())

    def test_csv_absent(self):
        lot = BatchProcessor(self.csv, self.journal)
        with self.assertRaises(LectureError):
            with lot:
                pass
        self.assertTrue(lot.journal.fichier.closed)
        self.assertIn("ERREUR ouverture", self.lire_journal())

    def test_csv_illisible(self):
        with self.assertRaises(LectureError):
            self.traiter(b"\xff\xfe\xff")

    def test_journal_inaccessible(self):
        with self.assertRaises(EcritureError):
            with BatchProcessor(self.csv, self.dossier):
                pass


if __name__ == "__main__":
    unittest.main()
