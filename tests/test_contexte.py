"""Essais du script de contexte, sur des projets fabriqués dans un dossier temporaire.

Usage : python -I tests/test_contexte.py
"""
import os, subprocess, sys, tempfile, time, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "session-contexte.py"


def lance(mode, dossier):
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), mode, str(dossier)], capture_output=True)
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")
    return r.stdout.decode("utf-8").replace("\r\n", "\n")


class Contexte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = Path(self.tmp.name) / "mon projet"
        (self.p / "project-state").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def ecrit(self, nom, texte, age=0):
        f = self.p / "project-state" / nom
        f.write_text(texte, encoding="utf-8")
        if age:
            os.utime(f, (time.time() - age,) * 2)

    def test_projet_sans_memoire(self):
        (self.p / "project-state").rmdir()
        for mode in ("demarrer", "cloturer", "controle"):
            self.assertNotIn("en panne", lance(mode, self.p))
        self.assertIn("pas encore de project-state/", lance("demarrer", self.p))

    def test_petit_etat_montre_en_entier(self):
        self.ecrit("STATE.md", "# État\n\nTout va bien.\n\n## Fin\nDernière ligne.\n")
        self.assertIn("Dernière ligne.", lance("demarrer", self.p))

    def test_gros_etat_en_extrait_avec_ses_blocages(self):
        gros = "# État\n\n" + "".join(f"## Partie {i}\n" + "texte " * 200 + "\n" for i in range(20))
        self.ecrit("STATE.md", gros + "## Blocages\nAttend la clé du fournisseur.\n")
        s = lance("demarrer", self.p)
        self.assertIn("Attend la clé du fournisseur.", s)
        self.assertIn("la suite commence ligne", s)
        self.assertLess(len(s), 12_000)

    def test_haut_du_backlog_par_sections_entieres(self):
        self.ecrit("next-tasks.md", "# Suite\n\n## Un\npremier\n\n## Deux\nsecond\n\n## Trois\n" + "x " * 3000)
        s = lance("demarrer", self.p)
        self.assertIn("premier", s)
        self.assertIn("second", s)
        self.assertIn("## Trois", s)
        self.assertNotIn("x x x", s)

    def test_sens_du_journal(self):
        self.ecrit("changelog.md", "# J\n\n## 2026-02-01\na\n\n## 2026-01-01\nb\n")
        self.assertIn("nouvelle entrée en tête", lance("cloturer", self.p))
        self.ecrit("changelog.md", "# J\n\n## 2026-01-01\nb\n\n## 2026-02-01\na\n")
        self.assertIn("EN FIN", lance("cloturer", self.p))

    def test_controle_reclame_un_journal_oublie(self):
        self.ecrit("changelog.md", "# J\n", age=7200)
        self.assertIn("À CORRIGER : changelog.md", lance("controle", self.p))
        self.ecrit("changelog.md", "# J\n")
        self.assertIn("rien à corriger", lance("controle", self.p))


if __name__ == "__main__":
    unittest.main()
