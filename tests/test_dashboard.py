# SPDX-License-Identifier: Apache-2.0
"""End-to-end tests of the dashboard generator on the synthetic example data.

Standard library only: run with `python3 -m unittest discover -s tests -v`.
The dashboard modules read their settings from environment variables at import
time, so each script is run in a subprocess with its own environment.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELE = ROOT / "skills" / "dashboard-boucle" / "modele"
GEN_DATA = ROOT / "skills" / "dashboard-boucle" / "donnees-exemple" / "generer-donnees.py"


def run(args, env=None, cwd=None):
    full_env = dict(os.environ, **(env or {}))
    return subprocess.run([sys.executable, *args], cwd=cwd, env=full_env,
                          capture_output=True, text=True, timeout=120)


class DashboardEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.demo = pathlib.Path(cls.tmp.name) / "demo"
        r = run([str(GEN_DATA), str(cls.demo)])
        assert r.returncode == 0, r.stderr
        cls.env = {
            "DASH_MOTEUR": str(cls.demo / "etat-boucle"),
            "DASH_DIR": str(cls.demo / "tableau"),
            # never read the real ~/.claude/projects of the machine running the tests
            "DASH_TRANSCRIPTS": str(pathlib.Path(cls.tmp.name) / "no-transcripts"),
        }

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_example_data_is_complete(self):
        for rel in ["etat-boucle/journal-arbre.jsonl", "etat-boucle/journal-wf-etat.json",
                    "tableau/resultats-moteur.jsonl", "tableau/dashboard.config.json"]:
            self.assertTrue((self.demo / rel).is_file(), rel)
        for p in self.demo.rglob("*.json"):
            json.loads(p.read_text(encoding="utf-8"))
        for p in self.demo.rglob("*.jsonl"):
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    json.loads(line)

    def test_committed_example_data_matches_generator(self):
        committed = GEN_DATA.parent
        for f in sorted(self.demo.rglob("*")):
            if f.is_file():
                rel = f.relative_to(self.demo)
                with self.subTest(file=str(rel)):
                    self.assertEqual((committed / rel).read_bytes(), f.read_bytes())

    def test_generer_writes_page_with_injected_data(self):
        r = run(["generer.py"], env=self.env, cwd=MODELE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"passes: 4 champion: \S")
        html = (self.demo / "tableau" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("/*DATA*/", html)
        m = re.search(r"var DATA=(\{.*?\});\n", html, re.S)
        self.assertIsNotNone(m, "DATA block not found in index.html")
        data = json.loads(m.group(1))
        self.assertEqual(len(data["histoire"]["passes"]), 4)
        self.assertEqual(data["cats"], ["claire", "multiple", "floue", "vide", "piege", "hostile"])
        self.assertTrue(data["etapes"])
        # the page must not load anything from the network
        self.assertNotRegex(html, r"""(src|href)=["']https?://""")

    def test_etat_passe_writes_valid_json(self):
        r = run(["etat-passe.py"], env=self.env, cwd=MODELE)
        self.assertEqual(r.returncode, 0, r.stderr)
        etat = json.loads((self.demo / "tableau" / "etat-passe.json").read_text(encoding="utf-8"))
        self.assertIsInstance(etat, dict)
        self.assertIn("histoire", etat)

    def test_generer_also_writes_pass_state(self):
        """The demo of the README works with generer.py alone: the page finds etat-passe.json."""
        (self.demo / "tableau" / "etat-passe.json").unlink(missing_ok=True)
        r = run(["generer.py"], env=self.env, cwd=MODELE)
        self.assertEqual(r.returncode, 0, r.stderr)
        etat = json.loads((self.demo / "tableau" / "etat-passe.json").read_text(encoding="utf-8"))
        self.assertEqual(len(etat["histoire"]["passes"]), 4)

    def test_missing_state_folder_is_an_error(self):
        with tempfile.TemporaryDirectory() as t:
            env = {"DASH_MOTEUR": t + "/absent", "DASH_DIR": t + "/tableau", "DASH_TRANSCRIPTS": ""}
            r = run(["generer.py"], env=env, cwd=MODELE)
            self.assertEqual(r.returncode, 2)
            self.assertIn("DASH_MOTEUR", r.stderr)
            self.assertFalse((pathlib.Path(t) / "tableau" / "index.html").exists())

    def test_empty_state_folder_still_writes_a_page(self):
        with tempfile.TemporaryDirectory() as t:
            pathlib.Path(t, "etat").mkdir()
            env = {"DASH_MOTEUR": t + "/etat", "DASH_DIR": t + "/tableau", "DASH_TRANSCRIPTS": ""}
            r = run(["generer.py"], env=env, cwd=MODELE)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((pathlib.Path(t) / "tableau" / "index.html").is_file())

    def test_help(self):
        r = run(["generer.py", "--help"], cwd=MODELE)
        self.assertEqual(r.returncode, 0)
        self.assertIn("DASH_MOTEUR", r.stdout)


class RenameMachines(unittest.TestCase):
    def test_only_json_values_are_renamed(self):
        with tempfile.TemporaryDirectory() as t:
            pathlib.Path(t, "dashboard.config.json").write_text(
                json.dumps({"noms_postes": {"gpu1": "Station A"}}), encoding="utf-8")
            code = ("import noms_postes, json;"
                    "print(noms_postes.renommer(json.dumps({'gpu1': 'gpu1', 'l': ['gpu1', 'gpu12']})))")
            r = run(["-c", code], env={"DASH_DIR": t, "DASH_TRANSCRIPTS": t + "/none"}, cwd=MODELE)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout),
                             {"gpu1": "Station A", "l": ["Station A", "gpu12"]})


class StepClassification(unittest.TestCase):
    """Each engine label lands in the right dashboard step (regression: a catch-all pattern swallowed them)."""

    def classify(self, labels):
        code = ("import importlib.util, json, sys;"
                "s = importlib.util.spec_from_file_location('ep', 'etat-passe.py');"
                "m = importlib.util.module_from_spec(s); s.loader.exec_module(m);"
                "print(json.dumps([m.classer(l) for l in json.loads(sys.argv[1])]))")
        with tempfile.TemporaryDirectory() as t:
            r = run(["-c", code, json.dumps(labels)],
                    env={"DASH_DIR": t + "/", "DASH_MOTEUR": t + "/", "DASH_TRANSCRIPTS": ""}, cwd=MODELE)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_labels(self):
        cases = {
            "lance examen t3": "examen",
            "geste 2 t1": "essais",
            "sauve etat t3": "memoire",
            "journal t2": "memoire",
            "niveau 2 t4": "methode",
            "propositions t4": "methode",
            "label inconnu": "autres",
        }
        self.assertEqual(dict(zip(cases, self.classify(list(cases)))), cases)


if __name__ == "__main__":
    unittest.main()
